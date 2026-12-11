"""Cited question answering over the local index, with conversation history."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol

from app.config import get_settings
from app.db import connect
from app.services.ingestion import cosine_similarity, embed_text

TOKEN_RE = re.compile(r"[a-z0-9]+")
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?")
MAX_TITLE = 80


class ConversationNotFound(LookupError):
    """No conversation exists with the requested id."""


class EmptyQuestion(ValueError):
    """The question has no readable text."""


class ProviderError(RuntimeError):
    """The configured answer provider could not produce an answer."""


@dataclass(frozen=True)
class Passage:
    index: int
    chunk_id: str
    document_id: str
    document_name: str
    page: int
    text: str
    score: float


class AnswerProvider(Protocol):
    name: str

    def answer(self, question: str, passages: list[Passage]) -> str: ...


def _tokens(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.lower()))


def _sentences(text: str) -> list[str]:
    return [sentence.strip() for sentence in SENTENCE_RE.findall(text) if sentence.strip()]


class MockAnswerProvider:
    """Deterministic extractive answer: quotes the best sentence and cites it."""

    name = "mock"

    def answer(self, question: str, passages: list[Passage]) -> str:
        if not passages:
            return (
                "I could not find a passage in the indexed documents that answers that question. "
                "Add a source or rephrase the question to use different words."
            )

        asked = _tokens(question)
        quoted: list[str] = []
        for passage in passages[:3]:
            sentences = _sentences(passage.text) or [passage.text]
            best = max(sentences, key=lambda sentence: len(_tokens(sentence) & asked))
            quoted.append(f"{best.strip()} [{passage.index}]")

        return (
            "Here is what the indexed passages support:\n\n"
            + " ".join(quoted)
            + "\n\nThese are the closest matches in the local index. Open a citation to read the "
            "full passage before relying on the answer."
        )


class OpenAIProvider:
    """Optional OpenAI-compatible chat provider, configured by env vars."""

    name = "openai"

    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    def answer(self, question: str, passages: list[Passage]) -> str:
        if not passages:
            return MockAnswerProvider().answer(question, passages)

        context = "\n\n".join(
            f"[{passage.index}] {passage.document_name}, page {passage.page}: {passage.text}"
            for passage in passages
        )
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Answer only from the supplied passages. Cite each claim with its bracketed "
                        "passage number, for example [1]. If the passages do not answer the question, "
                        "say so instead of guessing."
                    ),
                },
                {"role": "user", "content": f"Question: {question}\n\nPassages:\n{context}"},
            ],
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = json.load(response)
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            raise ProviderError("The configured answer provider could not be reached.") from exc

        try:
            content = body["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("The configured answer provider returned an unusable response.") from exc
        if not content:
            raise ProviderError("The configured answer provider returned an empty answer.")
        return content


def get_provider() -> AnswerProvider:
    settings = get_settings()
    if settings.mock_mode:
        return MockAnswerProvider()
    if settings.llm_provider == "openai":
        if not settings.llm_api_key:
            raise ProviderError(
                "DOCUMIND_LLM_PROVIDER is openai but DOCUMIND_LLM_API_KEY is not set. "
                "Use the default mock provider or configure a key."
            )
        return OpenAIProvider(settings.llm_api_key, settings.llm_base_url, settings.llm_model)
    raise ProviderError(
        f"Unknown provider '{settings.llm_provider}'. Set DOCUMIND_LLM_PROVIDER to mock or openai."
    )


def retrieve(
    question: str,
    document_ids: list[str] | None = None,
    top_k: int | None = None,
    min_score: float | None = None,
) -> list[Passage]:
    settings = get_settings()
    top_k = top_k if top_k is not None else settings.retrieval_top_k
    min_score = min_score if min_score is not None else settings.retrieval_min_score
    query_vector = embed_text(question, settings.embedding_dim)

    query = """
        SELECT chunks.id, chunks.document_id, chunks.page, chunks.text, chunks.embedding,
               documents.filename
        FROM chunks
        JOIN documents ON documents.id = chunks.document_id
        WHERE documents.status = 'indexed'
    """
    parameters: list[str] = []
    if document_ids:
        placeholders = ", ".join("?" for _ in document_ids)
        query += f" AND chunks.document_id IN ({placeholders})"
        parameters.extend(document_ids)

    with connect() as connection:
        rows = connection.execute(query, parameters).fetchall()

    scored: list[Passage] = []
    for row in rows:
        score = cosine_similarity(query_vector, json.loads(row["embedding"]))
        if score < min_score:
            continue
        scored.append(
            Passage(
                index=0,
                chunk_id=row["id"],
                document_id=row["document_id"],
                document_name=row["filename"],
                page=row["page"],
                text=row["text"],
                score=round(score, 4),
            )
        )

    scored.sort(key=lambda passage: (-passage.score, passage.document_name, passage.page))
    return [
        Passage(
            index=index,
            chunk_id=passage.chunk_id,
            document_id=passage.document_id,
            document_name=passage.document_name,
            page=passage.page,
            text=passage.text,
            score=passage.score,
        )
        for index, passage in enumerate(scored[:top_k], start=1)
    ]


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _new_id() -> str:
    return uuid.uuid4().hex


def _title(question: str) -> str:
    cleaned = " ".join(question.split())
    return cleaned if len(cleaned) <= MAX_TITLE else cleaned[: MAX_TITLE - 3].rstrip() + "..."


def list_conversations() -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT conversations.*, COUNT(messages.id) AS message_count
            FROM conversations
            LEFT JOIN messages ON messages.conversation_id = conversations.id
            GROUP BY conversations.id
            ORDER BY conversations.updated_at DESC
            """
        ).fetchall()
    return [_conversation_summary(row) for row in rows]


def get_conversation(conversation_id: str) -> dict[str, Any]:
    with connect() as connection:
        row = connection.execute(
            """
            SELECT conversations.*, COUNT(messages.id) AS message_count
            FROM conversations
            LEFT JOIN messages ON messages.conversation_id = conversations.id
            WHERE conversations.id = ?
            GROUP BY conversations.id
            """,
            (conversation_id,),
        ).fetchone()
        if row is None:
            raise ConversationNotFound(conversation_id)

        message_rows = connection.execute(
            """
            SELECT * FROM messages WHERE conversation_id = ?
            ORDER BY created_at, rowid
            """,
            (conversation_id,),
        ).fetchall()

    conversation = _conversation_summary(row)
    conversation["messages"] = [_message(row) for row in message_rows]
    return conversation


def delete_conversation(conversation_id: str) -> None:
    with connect() as connection:
        cursor = connection.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        if cursor.rowcount == 0:
            raise ConversationNotFound(conversation_id)


def ask(
    question: str,
    document_ids: list[str] | None = None,
    conversation_id: str | None = None,
) -> dict[str, Any]:
    text = " ".join((question or "").split())
    if not text:
        raise EmptyQuestion("Enter a question to ask about the indexed documents.")

    provider = get_provider()

    if conversation_id:
        existing = get_conversation(conversation_id)
        scope: list[str] = existing["document_ids"]
        title = existing["title"]
    else:
        scope = [document_id for document_id in (document_ids or []) if document_id]
        title = _title(text)

    passages = retrieve(text, scope)
    content = provider.answer(text, passages)
    citations = [
        {
            "index": passage.index,
            "chunk_id": passage.chunk_id,
            "document_id": passage.document_id,
            "document_name": passage.document_name,
            "page": passage.page,
            "quote": passage.text,
            "score": passage.score,
        }
        for passage in passages
    ]

    now = _now()
    with connect() as connection:
        if not conversation_id:
            conversation_id = _new_id()
            connection.execute(
                """
                INSERT INTO conversations (id, title, document_ids, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (conversation_id, title, json.dumps(scope), now, now),
            )
        connection.execute(
            """
            INSERT INTO messages (id, conversation_id, role, content, citations, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (_new_id(), conversation_id, "user", text, "[]", now),
        )
        connection.execute(
            """
            INSERT INTO messages (id, conversation_id, role, content, citations, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (_new_id(), conversation_id, "assistant", content, json.dumps(citations), now),
        )
        connection.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?", (now, conversation_id)
        )

    return get_conversation(conversation_id)


def _conversation_summary(row: Any) -> dict[str, Any]:
    return {
        "id": row["id"],
        "title": row["title"],
        "document_ids": json.loads(row["document_ids"]),
        "message_count": row["message_count"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _message(row: Any) -> dict[str, Any]:
    return {
        "id": row["id"],
        "role": row["role"],
        "content": row["content"],
        "citations": json.loads(row["citations"]),
        "created_at": row["created_at"],
    }

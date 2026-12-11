"""Deterministic study tools: summary, key points, notes and flashcards."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import UTC, datetime
from typing import Any

from app.db import connect

TOKEN_RE = re.compile(r"[a-z0-9]+")
SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?")
MAX_SUMMARY = 700
MAX_POINT = 260
MAX_KEY_POINTS = 6
MAX_FLASHCARDS = 8
MAX_OUTLINE_PAGES = 12

STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "also", "an", "and",
    "any", "are", "as", "at", "be", "because", "been", "before", "being", "below",
    "between", "both", "but", "by", "can", "could", "did", "do", "does", "doing",
    "down", "during", "each", "few", "for", "from", "further", "had", "has", "have",
    "having", "he", "her", "here", "hers", "herself", "him", "himself", "his", "how",
    "i", "if", "in", "into", "is", "it", "its", "itself", "just", "me", "more",
    "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
    "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "same",
    "she", "should", "so", "some", "such", "than", "that", "the", "their", "theirs",
    "them", "themselves", "then", "there", "these", "they", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "we", "were",
    "what", "when", "where", "which", "while", "who", "whom", "why", "will", "with",
    "would", "you", "your", "yours", "yourself", "yourselves",
}


class StudyNotFound(LookupError):
    """No study set has been generated for the document yet."""


class EmptyDocumentStudy(ValueError):
    """The document has no readable sentences to study."""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _sentences(pages: list[str]) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    for page_number, page in enumerate(pages, start=1):
        for sentence in SENTENCE_RE.findall(page):
            cleaned = " ".join(sentence.split())
            if len(cleaned) >= 24:
                found.append((page_number, cleaned))
    return found


def _tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def _trim(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def _summary(sentences: list[tuple[int, str]]) -> str:
    chosen: list[str] = []
    seen: set[str] = set()
    for _, sentence in sentences:
        key = sentence.lower()
        if key in seen:
            continue
        seen.add(key)
        chosen.append(sentence)
        if sum(len(item) for item in chosen) >= MAX_SUMMARY or len(chosen) >= 3:
            break
    if not chosen:
        raise EmptyDocumentStudy("No readable sentences were found in the document.")
    return _trim(" ".join(chosen), MAX_SUMMARY)


def _key_points(sentences: list[tuple[int, str]]) -> list[tuple[int, str]]:
    scored: list[tuple[float, int, str]] = []
    seen: set[str] = set()
    for position, (page, sentence) in enumerate(sentences):
        key = sentence.lower()
        if key in seen:
            continue
        seen.add(key)
        words = [token for token in _tokens(sentence) if token not in STOPWORDS]
        score = float(len(words)) + (3.0 if any(char.isdigit() for char in sentence) else 0.0)
        score -= position * 0.05
        scored.append((score, page, sentence))

    scored.sort(key=lambda item: (-item[0], item[1]))
    top = scored[:MAX_KEY_POINTS]
    top.sort(key=lambda item: item[1])
    return [(page, _trim(sentence, MAX_POINT)) for _, page, sentence in top]


def _keyword(sentence: str) -> str:
    words = [token for token in _tokens(sentence) if len(token) > 3 and token not in STOPWORDS]
    if not words:
        return "this passage"
    return Counter(words).most_common(1)[0][0]


def _flashcards(points: list[tuple[int, str]]) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    for page, sentence in points[:MAX_FLASHCARDS]:
        keyword = _keyword(sentence)
        question = f"On page {page}, what does the document say about “{keyword}”?"
        card_id = hashlib.sha1(sentence.encode("utf-8")).hexdigest()[:12]
        cards.append(
            {"id": card_id, "question": question, "answer": sentence, "page": page}
        )
    return cards


def _notes(document_name: str, summary: str, points: list[tuple[int, str]], pages: list[str]) -> str:
    lines = [f"# Notes — {document_name}", "", "## Summary", summary, "", "## Key points"]
    lines.extend(f"- {sentence}" for _, sentence in points)
    lines.extend(["", "## Outline"])

    written = 0
    for page_number, page in enumerate(pages, start=1):
        first = ""
        for sentence in SENTENCE_RE.findall(page):
            cleaned = " ".join(sentence.split())
            if cleaned:
                first = cleaned
                break
        if not first:
            continue
        lines.extend(["", f"### Page {page_number}", f"- {_trim(first, MAX_POINT)}"])
        written += 1
        if written >= MAX_OUTLINE_PAGES:
            break

    return "\n".join(lines).strip() + "\n"


def _row_to_study(row: Any) -> dict[str, Any]:
    return {
        "document_id": row["document_id"],
        "document_name": row["document_name"],
        "summary": row["summary"],
        "key_points": json.loads(row["key_points"]),
        "notes": row["notes"],
        "flashcards": json.loads(row["flashcards"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def get_study_set(document_id: str) -> dict[str, Any]:
    with connect() as connection:
        row = connection.execute(
            """
            SELECT study_sets.*, documents.filename AS document_name
            FROM study_sets
            JOIN documents ON documents.id = study_sets.document_id
            WHERE study_sets.document_id = ?
            """,
            (document_id,),
        ).fetchone()
    if row is None:
        raise StudyNotFound(document_id)
    return _row_to_study(row)


def generate_study_set(document_id: str) -> dict[str, Any]:
    with connect() as connection:
        row = connection.execute(
            "SELECT filename, pages_json FROM documents WHERE id = ?", (document_id,)
        ).fetchone()
    if row is None:
        raise StudyNotFound(document_id)

    pages = json.loads(row["pages_json"])
    document_name = row["filename"]
    sentences = _sentences(pages)
    if not sentences:
        raise EmptyDocumentStudy("No readable sentences were found in the document.")

    summary = _summary(sentences)
    points = _key_points(sentences)
    cards = _flashcards(points)
    notes = _notes(document_name, summary, points, pages)
    now = _now()

    with connect() as connection:
        existing = connection.execute(
            "SELECT created_at FROM study_sets WHERE document_id = ?", (document_id,)
        ).fetchone()
        created_at = existing["created_at"] if existing else now
        connection.execute(
            """
            INSERT INTO study_sets (
                document_id, summary, key_points, notes, flashcards, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(document_id) DO UPDATE SET
                summary = excluded.summary,
                key_points = excluded.key_points,
                notes = excluded.notes,
                flashcards = excluded.flashcards,
                updated_at = excluded.updated_at
            """,
            (
                document_id,
                summary,
                json.dumps([sentence for _, sentence in points]),
                notes,
                json.dumps(cards),
                created_at,
                now,
            ),
        )
    return get_study_set(document_id)


def _export_notes(notes: str) -> str:
    """Nest the stored notes under the export's own headings."""
    lines: list[str] = []
    for line in notes.strip().splitlines():
        if line.startswith("# "):
            continue  # drop the notes title; the export already has one
        if line.startswith("##"):
            line = "#" + line  # demote so it sits under "## Notes and outline"
        lines.append(line)
    return "\n".join(lines).strip()


def export_markdown(document_id: str) -> tuple[str, str]:
    try:
        study = get_study_set(document_id)
    except StudyNotFound:
        study = generate_study_set(document_id)

    lines = [f"# {study['document_name']} — study notes", "", "## Summary", study["summary"], ""]
    lines.append("## Key points")
    lines.extend(f"- {point}" for point in study["key_points"])

    notes = _export_notes(study["notes"])
    if notes:
        lines.extend(["", "## Notes and outline", "", notes])

    lines.extend(["", "## Flashcards"])
    for card in study["flashcards"]:
        lines.extend(["", f"**Q:** {card['question']}", f"**A:** {card['answer']}"])

    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "-", study["document_name"]).strip("-") or "document"
    filename = f"{safe_name}-study.md"
    return filename, "\n".join(lines).strip() + "\n"

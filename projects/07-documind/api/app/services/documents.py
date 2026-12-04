"""Persistence and ingestion orchestration for documents and chunks."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from app.config import get_settings
from app.db import connect
from app.services.ingestion import (
    SAMPLE_DOCUMENTS,
    EmptyDocument,
    chunk_pages,
    embed_text,
    extract_document,
)


class DocumentNotFound(LookupError):
    """No document exists with the requested id."""


class DocumentTooLarge(ValueError):
    """The upload exceeds the configured size limit."""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _new_id() -> str:
    return uuid.uuid4().hex


def ingest_document(filename: str, content_type: str, data: bytes) -> str:
    settings = get_settings()
    if len(data) > settings.max_upload_bytes:
        raise DocumentTooLarge(
            f"File is larger than the {settings.max_upload_bytes // (1024 * 1024)} MB limit."
        )

    extracted = extract_document(filename, content_type, data)
    chunks = chunk_pages(extracted.pages, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        raise EmptyDocument("No readable text was found in the file.")

    document_id = _new_id()
    now = _now()
    char_count = sum(len(page) for page in extracted.pages)

    with connect() as connection:
        connection.execute(
            """
            INSERT INTO documents (
                id, filename, content_type, size_bytes, pages, char_count, status,
                chunk_count, pages_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                document_id,
                filename or "untitled",
                content_type or "application/octet-stream",
                len(data),
                extracted.page_count,
                char_count,
                "indexed",
                len(chunks),
                json.dumps(extracted.pages),
                now,
                now,
            ),
        )
        _replace_chunks(connection, document_id, chunks, settings.embedding_dim, now)
        connection.execute(
            "UPDATE documents SET chunk_count = ? WHERE id = ?", (len(chunks), document_id)
        )
    return document_id


def _replace_chunks(connection: Any, document_id: str, chunks: list[Any], dim: int, now: str) -> None:
    connection.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
    for index, chunk in enumerate(chunks):
        embedding = embed_text(chunk.text, dim)
        connection.execute(
            """
            INSERT INTO chunks (
                id, document_id, chunk_index, page, text, embedding, char_count, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _new_id(),
                document_id,
                index,
                chunk.page,
                chunk.text,
                json.dumps(embedding),
                len(chunk.text),
                now,
            ),
        )


def list_documents() -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM documents ORDER BY created_at DESC, filename"
        ).fetchall()
    return [_summary(row) for row in rows]


def get_document(document_id: str, include_chunks: bool = True) -> dict[str, Any]:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM documents WHERE id = ?", (document_id,)
        ).fetchone()
        if row is None:
            raise DocumentNotFound(document_id)

        document = _summary(row)
        if include_chunks:
            chunk_rows = connection.execute(
                """
                SELECT id, chunk_index, page, text, char_count
                FROM chunks WHERE document_id = ? ORDER BY chunk_index
                """,
                (document_id,),
            ).fetchall()
            document["chunks"] = [_chunk_summary(chunk) for chunk in chunk_rows]
        return document


def delete_document(document_id: str) -> None:
    with connect() as connection:
        cursor = connection.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        if cursor.rowcount == 0:
            raise DocumentNotFound(document_id)


def reindex_document(document_id: str) -> dict[str, Any]:
    settings = get_settings()
    with connect() as connection:
        row = connection.execute(
            "SELECT pages_json FROM documents WHERE id = ?", (document_id,)
        ).fetchone()
        if row is None:
            raise DocumentNotFound(document_id)

        pages = json.loads(row["pages_json"])
        chunks = chunk_pages(pages, settings.chunk_size, settings.chunk_overlap)
        if not chunks:
            raise EmptyDocument("No readable text was found in the file.")

        now = _now()
        _replace_chunks(connection, document_id, chunks, settings.embedding_dim, now)
        connection.execute(
            "UPDATE documents SET status = ?, chunk_count = ?, updated_at = ? WHERE id = ?",
            ("indexed", len(chunks), now, document_id),
        )
    return get_document(document_id)


def seed_demo_documents() -> int:
    settings = get_settings()
    if not settings.seed_demo:
        return 0

    with connect() as connection:
        count = connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    if count:
        return 0

    for sample in SAMPLE_DOCUMENTS:
        data = "\f".join(sample["pages"]).encode("utf-8")
        ingest_document(str(sample["filename"]), str(sample["content_type"]), data)
    return len(SAMPLE_DOCUMENTS)


def _summary(row: Any) -> dict[str, Any]:
    return {
        "id": row["id"],
        "filename": row["filename"],
        "content_type": row["content_type"],
        "size_bytes": row["size_bytes"],
        "pages": row["pages"],
        "char_count": row["char_count"],
        "status": row["status"],
        "chunk_count": row["chunk_count"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _chunk_summary(row: Any) -> dict[str, Any]:
    text = row["text"]
    preview = text if len(text) <= 220 else text[:217].rstrip() + "..."
    return {
        "id": row["id"],
        "index": row["chunk_index"],
        "page": row["page"],
        "char_count": row["char_count"],
        "preview": preview,
    }

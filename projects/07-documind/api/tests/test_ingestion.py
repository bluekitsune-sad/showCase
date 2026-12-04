"""Unit tests for extraction, chunking and local embeddings."""

import pytest

from app.services.ingestion import (
    EmptyDocument,
    UnsupportedFileType,
    chunk_pages,
    embed_text,
    extract_document,
)


def test_chunk_pages_respects_size_and_page() -> None:
    pages = ["First paragraph. " * 30 + "\n\nSecond paragraph. " * 30]
    chunks = chunk_pages(pages, chunk_size=200, overlap=40)

    assert len(chunks) > 1
    assert all(chunk.page == 1 for chunk in chunks)
    assert all(len(chunk.text) <= 200 for chunk in chunks)


def test_embedding_is_deterministic_and_normalized() -> None:
    left = embed_text("Aster desk lamp manual")
    right = embed_text("Aster desk lamp manual")

    assert left == right
    assert len(left) == 256
    norm = sum(component * component for component in left) ** 0.5
    assert abs(norm - 1.0) < 1e-3
    assert left != embed_text("A different document about contracts")


def test_text_extraction_splits_on_page_break() -> None:
    data = b"Page one text.\n\nMore.\fPage two text."
    extracted = extract_document("notes.txt", "text/plain", data)

    assert extracted.page_count == 2
    assert extracted.pages[0].startswith("Page one")


def test_unsupported_file_type_is_rejected() -> None:
    with pytest.raises(UnsupportedFileType):
        extract_document("photo.png", "image/png", b"\x89PNG\r\n")


def test_blank_text_is_rejected() -> None:
    with pytest.raises(EmptyDocument):
        extract_document("notes.txt", "text/plain", b"   \n\t  ")

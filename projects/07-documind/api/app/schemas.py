"""Response models for the document API."""

from pydantic import BaseModel


class ChunkSummary(BaseModel):
    id: str
    index: int
    page: int
    char_count: int
    preview: str


class DocumentSummary(BaseModel):
    id: str
    filename: str
    content_type: str
    size_bytes: int
    pages: int
    char_count: int
    status: str
    chunk_count: int
    created_at: str
    updated_at: str


class DocumentDetail(DocumentSummary):
    chunks: list[ChunkSummary]

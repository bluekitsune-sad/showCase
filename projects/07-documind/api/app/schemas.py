"""Request and response models for the document and Q&A API."""

from pydantic import BaseModel, Field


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


class Citation(BaseModel):
    index: int
    chunk_id: str
    document_id: str
    document_name: str
    page: int
    quote: str
    score: float


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    citations: list[Citation]
    created_at: str


class ConversationSummary(BaseModel):
    id: str
    title: str
    document_ids: list[str]
    message_count: int
    created_at: str
    updated_at: str


class ConversationDetail(ConversationSummary):
    messages: list[MessageOut]


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    document_ids: list[str] = Field(default_factory=list)
    conversation_id: str | None = None


class Flashcard(BaseModel):
    id: str
    question: str
    answer: str
    page: int


class StudySet(BaseModel):
    document_id: str
    document_name: str
    summary: str
    key_points: list[str]
    notes: str
    flashcards: list[Flashcard]
    created_at: str
    updated_at: str

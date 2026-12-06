"""Cited question answering and conversation history endpoints."""

from fastapi import APIRouter, HTTPException, status

from app.schemas import AskRequest, ConversationDetail, ConversationSummary
from app.services import qa

router = APIRouter(prefix="/conversations", tags=["qa"])


@router.get("", response_model=list[ConversationSummary])
def list_conversations() -> list[dict]:
    return qa.list_conversations()


@router.post("", response_model=ConversationDetail, status_code=status.HTTP_201_CREATED)
def ask_question(payload: AskRequest) -> dict:
    try:
        return qa.ask(payload.question, payload.document_ids, payload.conversation_id)
    except qa.ConversationNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found."
        ) from exc
    except qa.EmptyQuestion as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    except qa.ProviderError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: str) -> dict:
    try:
        return qa.get_conversation(conversation_id)
    except qa.ConversationNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found."
        ) from exc


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: str) -> None:
    try:
        qa.delete_conversation(conversation_id)
    except qa.ConversationNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found."
        ) from exc

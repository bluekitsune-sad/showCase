"""Document ingestion, listing, deletion and re-indexing endpoints."""

from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Response, UploadFile, status

from app.schemas import DocumentDetail, DocumentSummary, StudySet
from app.services import documents, study
from app.services.ingestion import EmptyDocument, IngestionError, UnsupportedFileType

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentDetail, status_code=status.HTTP_201_CREATED)
async def upload_document(file: Annotated[UploadFile, File()]) -> dict:
    data = await file.read()
    try:
        document_id = documents.ingest_document(
            file.filename or "untitled", file.content_type or "", data
        )
    except documents.DocumentTooLarge as exc:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=str(exc)
        ) from exc
    except UnsupportedFileType as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(exc)
        ) from exc
    except (EmptyDocument, IngestionError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    return documents.get_document(document_id)


@router.get("", response_model=list[DocumentSummary])
def list_documents() -> list[dict]:
    return documents.list_documents()


@router.get("/{document_id}", response_model=DocumentDetail)
def get_document(document_id: str) -> dict:
    try:
        return documents.get_document(document_id)
    except documents.DocumentNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found."
        ) from exc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str) -> None:
    try:
        documents.delete_document(document_id)
    except documents.DocumentNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found."
        ) from exc


@router.post("/{document_id}/reindex", response_model=DocumentDetail)
def reindex_document(document_id: str) -> dict:
    try:
        return documents.reindex_document(document_id)
    except documents.DocumentNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found."
        ) from exc
    except EmptyDocument as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc


@router.get("/{document_id}/study", response_model=StudySet)
def get_study_set(document_id: str) -> dict:
    try:
        return study.get_study_set(document_id)
    except study.StudyNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No study set has been generated for this document yet.",
        ) from exc


@router.post("/{document_id}/study", response_model=StudySet)
def generate_study_set(document_id: str) -> dict:
    try:
        return study.generate_study_set(document_id)
    except study.StudyNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found."
        ) from exc
    except study.EmptyDocumentStudy as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc


@router.get("/{document_id}/study/export")
def export_study_set(document_id: str) -> Response:
    try:
        filename, markdown = study.export_markdown(document_id)
    except study.StudyNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found."
        ) from exc
    except study.EmptyDocumentStudy as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc

    return Response(
        content=markdown,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

"""Dependency risk uploads: parse a manifest and return matched advisories."""

from typing import Annotated

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import get_settings
from app.schemas import DependencyReport
from app.services import dependencies as dependency_service

router = APIRouter(tags=["dependencies"])


@router.post("/dependencies/scan", response_model=DependencyReport, status_code=201)
async def scan_dependency_file(file: Annotated[UploadFile, File()]) -> DependencyReport:
    settings = get_settings()
    content = await file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"The file is larger than the {settings.max_upload_bytes} byte limit.",
        )
    try:
        return dependency_service.scan_dependencies(file.filename or "upload", content)
    except dependency_service.UnsupportedDependencyFile as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/dependencies", response_model=list[DependencyReport])
def list_dependency_reports() -> list[DependencyReport]:
    return dependency_service.list_reports()


@router.get("/dependencies/{report_id}", response_model=DependencyReport)
def get_dependency_report(report_id: str) -> DependencyReport:
    report = dependency_service.get_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Dependency report not found.")
    return report

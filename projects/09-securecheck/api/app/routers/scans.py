"""Scan requests, gated on a server-side verified target."""

from fastapi import APIRouter, HTTPException

from app.schemas import Scan
from app.services import targets as target_service

router = APIRouter(tags=["scans"])


@router.post("/targets/{target_id}/scans", response_model=Scan, status_code=201)
def create_scan(target_id: str) -> Scan:
    row = target_service.get_target_row(target_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    if row["verification_state"] != "verified":
        raise HTTPException(
            status_code=403,
            detail="Target is not verified. Complete the ownership challenge before requesting a scan.",
        )
    return target_service.create_scan(target_id)


@router.get("/targets/{target_id}/scans", response_model=list[Scan])
def list_scans(target_id: str) -> list[Scan]:
    row = target_service.get_target_row(target_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    return target_service.list_scans(target_id)

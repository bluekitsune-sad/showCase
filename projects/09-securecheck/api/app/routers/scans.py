"""Scan requests, gated on a server-side verified target."""

from fastapi import APIRouter, HTTPException

from app.schemas import Scan, ScanDetail, ScanDiff, ScanHistoryEntry
from app.services import passive
from app.services import targets as target_service

router = APIRouter(tags=["scans"])


@router.post("/targets/{target_id}/scans", response_model=ScanDetail, status_code=201)
def create_scan(target_id: str) -> ScanDetail:
    row = target_service.get_target_row(target_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    if row["verification_state"] != "verified":
        raise HTTPException(
            status_code=403,
            detail="Target is not verified. Complete the ownership challenge before requesting a scan.",
        )
    scan = target_service.create_scan(target_id)
    passive.run_scan(scan.id, row["domain"])
    detail = passive.get_scan_detail(scan.id)
    if detail is None:
        raise HTTPException(status_code=500, detail="Scan result could not be read.")
    return detail


@router.get("/targets/{target_id}/scans", response_model=list[Scan])
def list_scans(target_id: str) -> list[Scan]:
    row = target_service.get_target_row(target_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    return target_service.list_scans(target_id)


@router.get("/targets/{target_id}/scans/history", response_model=list[ScanHistoryEntry])
def get_scan_history(target_id: str) -> list[ScanHistoryEntry]:
    row = target_service.get_target_row(target_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    return passive.list_scan_history(target_id)


@router.get("/scans/{scan_id}/diff", response_model=ScanDiff)
def get_scan_diff(scan_id: str) -> ScanDiff:
    diff = passive.get_scan_diff(scan_id)
    if diff is None:
        raise HTTPException(status_code=404, detail="Scan not found.")
    return diff


@router.get("/scans/{scan_id}", response_model=ScanDetail)
def get_scan(scan_id: str) -> ScanDetail:
    detail = passive.get_scan_detail(scan_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Scan not found.")
    return detail

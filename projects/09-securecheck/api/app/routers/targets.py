"""Target onboarding and ownership verification endpoints."""

from fastapi import APIRouter, HTTPException

from app.schemas import Target, TargetCreate, VerificationResult
from app.services import targets as target_service
from app.services.verification import get_provider

router = APIRouter(prefix="/targets", tags=["targets"])


@router.get("", response_model=list[Target])
def list_targets() -> list[Target]:
    return target_service.list_targets()


@router.post("", response_model=Target, status_code=201)
def create_target(payload: TargetCreate) -> Target:
    return target_service.create_target(payload.domain, payload.method)


@router.get("/{target_id}", response_model=Target)
def get_target(target_id: str) -> Target:
    target = target_service.get_target(target_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    return target


@router.post("/{target_id}/verify", response_model=VerificationResult)
def verify_target(target_id: str) -> VerificationResult:
    row = target_service.get_target_row(target_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    verified, message = get_provider().check(
        row["domain"],
        row["verification_method"],
        row["verification_token"],
    )
    result = target_service.record_verification(target_id, verified, message)
    if result is None:
        raise HTTPException(status_code=404, detail="Target not found.")
    return result

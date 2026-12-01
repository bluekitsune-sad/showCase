"""Liveness endpoint used by the web shell and local checks."""

from datetime import UTC, datetime

from fastapi import APIRouter

from app.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, object]:
    settings: Settings = get_settings()
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.api_version,
        "environment": settings.environment,
        "mock_mode": settings.mock_mode,
        "embedding_model": settings.embedding_model,
        "time": datetime.now(UTC).isoformat(),
    }

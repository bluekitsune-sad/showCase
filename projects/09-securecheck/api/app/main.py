"""SecureCheck API entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.db import init_db
from app.routers import dependencies, health, scans, targets
from app.seed import seed_demo_data


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    seed_demo_data()
    yield


def create_app() -> FastAPI:
    settings: Settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.api_version,
        description=(
            "Passive, authorised website assessment: TLS, headers, cookies, DNS and dependency "
            "risk, reported in plain language. The demo runs against a deterministic mock "
            "explainer and never exploits or brute-forces a target."
        ),
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(targets.router)
    app.include_router(scans.router)
    app.include_router(dependencies.router)
    return app


app = create_app()

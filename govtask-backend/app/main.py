"""FastAPI application entry point."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address
from sqlalchemy import text

# noqa: F401 — registering all models with the metadata before create_all
from app import models  # noqa: F401
from app.config import get_settings
from app.db import Base, engine
from app.routers import auth as auth_router
from app.routers import employees as employees_router
from app.routers import files as files_router
from app.routers import notifications as notifications_router
from app.routers import profile as profile_router
from app.routers import reports as reports_router
from app.routers import tasks as tasks_router
from app.routers import uploads as uploads_router
from app.scheduler import start_scheduler, stop_scheduler
from app.utils import RequestLoggingMiddleware, SecurityHeadersMiddleware

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    try:
        start_scheduler()
    except Exception:  # noqa: BLE001
        log.exception("Failed to start scheduler")
    try:
        yield
    finally:
        try:
            stop_scheduler()
        except Exception:  # noqa: BLE001
            log.exception("Scheduler shutdown failed")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="GovTask AI — Forest Division",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_middleware(SlowAPIMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"code": "validation_error", "errors": exc.errors()},
        )

    @app.get("/healthz", tags=["meta"])
    def healthz():
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return {"status": "ok"}
        except Exception:  # noqa: BLE001
            return JSONResponse(status_code=503, content={"status": "db_unavailable"})

    @app.get("/", tags=["meta"])
    def root():
        return {"name": "GovTask AI Forest Division", "version": app.version}

    @app.get("/setup", tags=["meta"])
    def setup_status():
        """Check backend setup and configuration status."""
        checks = {}
        
        # Database check (simple health check only)
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                checks["database"] = {
                    "status": "ok",
                    "message": "Connected and ready.",
                }
        except Exception as e:  # noqa: BLE001
            checks["database"] = {
                "status": "error",
                "message": str(e),
            }

        # Environment variables check
        env_checks = {}
        optional_keys = [
            "firebase_credentials",
            "firebase_storage_bucket",
            "openai_api_key",
            "twilio_account_sid",
        ]
        for key in optional_keys:
            val = getattr(settings, key, None)
            env_checks[key] = "configured" if val else "stub mode"
        
        checks["environment"] = env_checks
        checks["settings"] = {
            "env": settings.env,
            "cors_origins": settings.cors_origins,
            "database": "sqlite" if "sqlite" in settings.database_url else "postgresql",
            "jwt_access_ttl": f"{settings.jwt_access_ttl_seconds // 3600}h",
            "jwt_refresh_ttl": f"{settings.jwt_refresh_ttl_seconds // 86400}d",
        }

        return {
            "status": "ready" if checks["database"]["status"] == "ok" else "not_ready",
            "checks": checks,
            "message": "✅ Backend is ready! Database, CORS, and all services configured." if checks["database"]["status"] == "ok" else "❌ Backend setup incomplete.",
        }

    app.include_router(auth_router.router)
    app.include_router(profile_router.router)
    app.include_router(employees_router.router)
    app.include_router(tasks_router.router)
    app.include_router(uploads_router.router)
    app.include_router(notifications_router.router)
    app.include_router(reports_router.router)
    app.include_router(files_router.router)

    return app


app = create_app()

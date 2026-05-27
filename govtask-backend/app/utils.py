"""Utility functions and helpers for backend operations."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

log = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all HTTP requests and responses for debugging."""

    async def dispatch(self, request: Request, call_next) -> Response:
        import time

        method = request.method
        path = request.url.path
        start_time = time.time()

        # Log request
        log.info(f"→ {method} {path}")

        try:
            response = await call_next(request)
            duration = time.time() - start_time
            log.info(
                f"← {method} {path} {response.status_code} ({duration:.3f}s)"
            )
            return response
        except Exception as e:
            duration = time.time() - start_time
            log.error(f"✗ {method} {path} error ({duration:.3f}s): {e}")
            raise


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return response


def format_response(data: Any, status: str = "success", message: str = None) -> dict:
    """Format API response consistently."""
    return {
        "status": status,
        "message": message,
        "data": data,
    }


def format_error(code: str, message: str, details: dict = None) -> dict:
    """Format error response consistently."""
    return {
        "status": "error",
        "code": code,
        "message": message,
        "details": details or {},
    }

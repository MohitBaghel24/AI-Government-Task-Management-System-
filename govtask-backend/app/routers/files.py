"""Serves locally-stored proof/voice files (development only).

In production this is replaced by Firebase Storage public URLs.
"""

from __future__ import annotations

import mimetypes
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import get_settings

router = APIRouter(prefix="/files", tags=["files"])


@router.get("/{path:path}")
def serve_file(path: str):
    settings = get_settings()
    root = os.path.normpath(settings.local_storage_root)
    abs_path = os.path.normpath(os.path.join(root, path))
    if not abs_path.startswith(root):
        raise HTTPException(status_code=400, detail="bad_path")
    if not os.path.isfile(abs_path):
        raise HTTPException(status_code=404, detail="not_found")
    media_type, _ = mimetypes.guess_type(abs_path)
    return FileResponse(abs_path, media_type=media_type or "application/octet-stream")

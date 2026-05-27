"""File storage adapter (Firebase Storage in prod, local FS in dev)."""

from __future__ import annotations

import logging
import os
import uuid
from dataclasses import dataclass
from typing import Protocol

from app.config import get_settings

log = logging.getLogger(__name__)


@dataclass
class StoredObject:
    key: str       # opaque locator (used for delete)
    url: str       # publicly retrievable URL


class StorageAdapter(Protocol):
    def upload(self, *, prefix: str, filename: str, content: bytes, content_type: str) -> StoredObject: ...
    def delete(self, key: str) -> None: ...


class LocalStorage:
    """Local filesystem adapter, served back through ``GET /files/...``."""

    def __init__(self, root: str, public_base: str) -> None:
        self._root = root
        self._public_base = public_base.rstrip("/")
        os.makedirs(self._root, exist_ok=True)

    def _safe_join(self, *parts: str) -> str:
        path = os.path.normpath(os.path.join(self._root, *parts))
        if not path.startswith(os.path.normpath(self._root)):
            raise ValueError("path traversal blocked")
        return path

    def upload(
        self, *, prefix: str, filename: str, content: bytes, content_type: str
    ) -> StoredObject:
        ext = os.path.splitext(filename)[1].lower() or ".bin"
        unique = f"{uuid.uuid4().hex}{ext}"
        rel = os.path.join(prefix.strip("/"), unique)
        abs_path = self._safe_join(rel)
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "wb") as f:
            f.write(content)
        url = f"{self._public_base}/{rel.replace(os.sep, '/')}"
        return StoredObject(key=rel, url=url)

    def delete(self, key: str) -> None:
        try:
            abs_path = self._safe_join(key)
            if os.path.exists(abs_path):
                os.remove(abs_path)
        except Exception:  # noqa: BLE001
            log.warning("Failed to delete local file %s", key, exc_info=True)


def get_storage() -> StorageAdapter:
    settings = get_settings()
    # We always use LocalStorage in this scaffold. To switch to Firebase
    # Storage, swap this factory out with a firebase_admin.storage adapter.
    return LocalStorage(settings.local_storage_root, settings.local_storage_public_base)

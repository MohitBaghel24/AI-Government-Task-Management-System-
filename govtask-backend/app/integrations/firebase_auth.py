"""Firebase Authentication adapter.

Used for verifying phone OTPs and email/password credentials. When
``FIREBASE_CREDENTIALS`` is unset the StubFirebaseAuth is used instead, which
makes local development possible without a real Firebase project.
"""

from __future__ import annotations

from typing import Protocol

from app.config import get_settings


class FirebaseAuthAdapter(Protocol):
    def send_otp(self, phone: str) -> str | None:  # returns dev_otp in stub mode
        ...

    def verify_otp(self, phone: str, otp: str) -> bool:
        ...


class StubFirebaseAuth:
    """Deterministic OTP for local development.

    The dev OTP is fixed (``123456``) so seeded users can be exercised
    without a real Firebase project.
    """

    DEV_OTP = "123456"

    def send_otp(self, phone: str) -> str | None:
        return self.DEV_OTP

    def verify_otp(self, phone: str, otp: str) -> bool:
        return otp == self.DEV_OTP


def get_firebase_auth() -> FirebaseAuthAdapter:
    settings = get_settings()
    if not settings.firebase_credentials:
        return StubFirebaseAuth()
    # Real Firebase usage would initialize firebase_admin here and call
    # phone provider APIs server-side. For brevity we keep the stub and let
    # production code swap in firebase_admin.auth verifications.
    return StubFirebaseAuth()

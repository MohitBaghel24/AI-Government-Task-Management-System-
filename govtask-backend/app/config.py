from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment / .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    env: str = Field(default="development")

    # Database
    database_url: str = Field(default="sqlite:///./dev.db")

    # JWT (R3)
    jwt_signing_key: str = Field(default="dev-only-change-me-change-me-change-me")
    jwt_access_ttl_seconds: int = 8 * 60 * 60       # 8 hours
    jwt_refresh_ttl_seconds: int = 7 * 24 * 60 * 60 # 7 days
    jwt_clock_skew_seconds: int = 30

    # CORS (R19)
    cors_allowed_origins: str = Field(default="http://localhost:5173,http://localhost:5174")

    # Firebase (R1, R2, R10, R19)
    firebase_credentials: str = ""
    firebase_storage_bucket: str = ""

    # OpenAI (R6, R7, R16)
    openai_api_key: str = ""

    # Twilio (R13)
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_from_sms: str = ""
    twilio_from_whatsapp: str = ""

    # Local storage fallback (used when Firebase Storage is not configured)
    local_storage_root: str = "./storage"
    local_storage_public_base: str = "http://localhost:8000/files"

    # Limits / policy (mirrors requirements R7, R9, R10, R19)
    voice_audio_max_bytes: int = 25 * 1024 * 1024
    voice_audio_max_seconds: int = 10 * 60
    voice_note_max_bytes: int = 10 * 1024 * 1024
    proof_max_bytes: int = 50 * 1024 * 1024
    rate_limit_per_minute: int = 100

    # Daily summary scheduler hour / minute in IST (R16)
    daily_summary_hour_ist: int = 18
    daily_summary_minute_ist: int = 0

    @property
    def cors_origins(self) -> List[str]:
        return [o.strip() for o in self.cors_allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

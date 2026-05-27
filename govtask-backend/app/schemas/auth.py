from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class PhoneStartIn(BaseModel):
    phone: str = Field(min_length=8, max_length=20)


class PhoneStartOut(BaseModel):
    sent: bool = True
    # In dev/stub mode this echoes the OTP so the UI can autofill it.
    dev_otp: str | None = None


class PhoneVerifyIn(BaseModel):
    phone: str
    otp: str


class EmailLoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshIn(BaseModel):
    refresh_token: str


class MeOut(BaseModel):
    id: str
    name: str
    role: str
    designation: str | None
    division_code: str
    division_name: str
    preferred_language: str
    phone: str | None
    email: str | None

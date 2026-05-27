from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class EmployeeCreateIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    designation: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=10, max_length=20)
    email: EmailStr | None = None
    role: Literal["employee"] = "employee"
    preferred_language: Literal["hi", "en"] = "hi"


class EmployeeUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    designation: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, min_length=10, max_length=20)
    preferred_language: Literal["hi", "en"] | None = None


class EmployeeOut(BaseModel):
    id: str
    name: str
    designation: str | None
    phone: str | None
    email: str | None
    role: str
    division_code: str
    division_name: str
    preferred_language: str
    is_active: bool

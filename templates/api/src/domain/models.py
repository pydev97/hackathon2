"""Domain models (Pydantic immutable DTOs with camelCase JSON)."""
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Base model: serialize camelCase, accept both cases on input."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        extra="forbid",
    )


# -------- User --------

UserRole = Literal["user", "admin"]


class User(CamelModel):
    id: UUID
    email: EmailStr
    role: UserRole
    is_active: bool
    email_verified_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class UserResponse(CamelModel):
    id: UUID
    email: EmailStr
    role: UserRole
    created_at: datetime


# -------- Auth --------

class RegisterRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenPair(CamelModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int  # seconds


class RefreshRequest(CamelModel):
    refresh_token: str


class AuthResponse(CamelModel):
    user: UserResponse
    tokens: TokenPair

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from app.config import settings


class SnippetCreate(BaseModel):
    content: str
    title: str | None = None
    language: str | None = None
    is_public: bool = False
    expires_in_seconds: int | None = None

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("контент не должен быть пустым")
        if len(value) > settings.max_content_length:
            raise ValueError(
                f"контент не должен быть длиннее {settings.max_content_length} символов"
            )
        return value

    @field_validator("title", "language")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if len(value) > settings.max_title_length:
            raise ValueError(
                f"заголовок не должен быть длиннее {settings.max_title_length} символов"
            )
        return value

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if len(value) > settings.max_language_length:
            raise ValueError(
                f"название языка не должно быть длиннее {settings.max_language_length} символов"
            )
        return value.lower()

    @field_validator("expires_in_seconds")
    @classmethod
    def validate_expires_in_seconds(cls, value: int | None) -> int | None:
        if value is None:
            return None
        if value <= 0:
            raise ValueError("срок жизни должен быть положительным числом")
        if value > settings.max_expires_in_seconds:
            raise ValueError(
                f"срок жизни не должен превышать {settings.max_expires_in_seconds} секунд"
            )
        return value


class SnippetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    content: str
    title: str | None
    language: str | None
    is_public: bool
    created_at: datetime
    expires_at: datetime | None


class PublicSnippetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str | None
    language: str | None
    created_at: datetime
    expires_at: datetime | None


class ErrorDetail(BaseModel):
    field: str | None = None
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody


def build_error_response(
    *, code: str, message: str, details: list[dict[str, Any]] | None = None
) -> dict[str, Any]:
    """собирает единый формат ошибки"""

    payload: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
        }
    }
    if details:
        payload["error"]["details"] = details
    return payload

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session

from app.models import Snippet
from app.schemas import SnippetCreate
from app.errors import SnippetExpiredError, SnippetNotFoundError


def utc_now() -> datetime:
    """возвращает текущее время в utc"""

    return datetime.now(timezone.utc)


def build_expires_at(expires_in_seconds: int | None) -> datetime | None:
    """вычисляет момент истечения срока жизни"""

    if expires_in_seconds is None:
        return None
    return utc_now() + timedelta(seconds=expires_in_seconds)


def is_expired(snippet: Snippet, now: datetime | None = None) -> bool:
    """проверяет истечение срока жизни сниппета"""

    current_time = now or utc_now()
    return (
        snippet.expires_at is not None and snippet.expires_at <= current_time
    )


def create_snippet(session: Session, payload: SnippetCreate) -> Snippet:
    """создает сниппет"""

    snippet = Snippet(
        content=payload.content,
        title=payload.title,
        language=payload.language,
        is_public=payload.is_public,
        expires_at=build_expires_at(payload.expires_in_seconds),
    )
    session.add(snippet)
    session.commit()
    session.refresh(snippet)
    return snippet


def get_snippet_or_raise(session: Session, snippet_id: UUID) -> Snippet:
    """возвращает сниппет или поднимает доменную ошибку"""

    snippet = session.get(Snippet, snippet_id)
    if snippet is None:
        raise SnippetNotFoundError
    if is_expired(snippet):
        raise SnippetExpiredError
    return snippet


def delete_snippet_or_raise(session: Session, snippet_id: UUID) -> None:
    """удаляет сниппет по идентификатору"""

    snippet = session.get(Snippet, snippet_id)
    if snippet is None:
        raise SnippetNotFoundError
    session.delete(snippet)
    session.commit()


def build_public_snippets_query(
    language: str | None = None,
) -> Select[tuple[Snippet]]:
    """строит запрос списка публичных сниппетов"""

    conditions = [
        Snippet.is_public.is_(True),
        or_(Snippet.expires_at.is_(None), Snippet.expires_at > utc_now()),
    ]
    if language is not None:
        conditions.append(Snippet.language == language)

    return (
        select(Snippet).where(*conditions).order_by(Snippet.created_at.desc())
    )


def list_public_snippets(
    session: Session, language: str | None = None
) -> list[Snippet]:
    """возвращает публичные неистекшие сниппеты"""

    query = build_public_snippets_query(language=language)
    return list(session.scalars(query).all())

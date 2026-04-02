from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import Depends, FastAPI, Query, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.errors import SnippetExpiredError, SnippetNotFoundError
from app.schemas import (
    ErrorResponse,
    PublicSnippetResponse,
    SnippetCreate,
    SnippetResponse,
    build_error_response,
)
from app.services import (
    create_snippet,
    delete_snippet_or_raise,
    get_snippet_or_raise,
    list_public_snippets,
)

app = FastAPI(title=settings.app_title)


def translate_validation_error(error: dict[str, Any]) -> dict[str, str | None]:
    """переводит ошибку валидации в единый формат"""

    error_type = error.get("type")
    loc = [str(item) for item in error.get("loc", []) if item != "body"]
    field = ".".join(loc) if loc else None

    message_map = {
        "missing": "поле обязательно",
        "uuid_parsing": "идентификатор должен быть корректным uuid",
        "string_type": "значение должно быть строкой",
        "int_parsing": "значение должно быть целым числом",
        "bool_parsing": "значение должно быть булевым",
    }

    return {
        "field": field,
        "message": message_map.get(
            error_type, error.get("msg", "некорректные данные")
        ),
    }


@app.exception_handler(SnippetNotFoundError)
async def handle_not_found(
    _: Request, __: SnippetNotFoundError
) -> JSONResponse:
    """обрабатывает отсутствие сниппета"""

    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=build_error_response(
            code="snippet_not_found",
            message="сниппет не найден",
        ),
    )


@app.exception_handler(SnippetExpiredError)
async def handle_expired(_: Request, __: SnippetExpiredError) -> JSONResponse:
    """обрабатывает истекший сниппет"""

    return JSONResponse(
        status_code=status.HTTP_410_GONE,
        content=build_error_response(
            code="snippet_expired",
            message="срок жизни сниппета истек",
        ),
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    """обрабатывает ошибки валидации запроса"""

    details = [translate_validation_error(error) for error in exc.errors()]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=build_error_response(
            code="validation_error",
            message="некорректные данные запроса",
            details=details,
        ),
    )


@app.post(
    "/snippets",
    response_model=SnippetResponse,
    status_code=status.HTTP_201_CREATED,
    responses={422: {"model": ErrorResponse}},
)
def create_snippet_view(
    payload: SnippetCreate,
    session: Session = Depends(get_db),
) -> SnippetResponse:
    """создает новый сниппет"""

    snippet = create_snippet(session, payload)
    return SnippetResponse.model_validate(snippet)


@app.get(
    "/snippets/public",
    response_model=list[PublicSnippetResponse],
    responses={422: {"model": ErrorResponse}},
)
def list_public_snippets_view(
    language: str | None = Query(default=None),
    session: Session = Depends(get_db),
) -> list[PublicSnippetResponse]:
    """возвращает список публичных сниппетов"""

    normalized_language = (
        language.strip().lower() if language and language.strip() else None
    )
    snippets = list_public_snippets(session, language=normalized_language)
    return [
        PublicSnippetResponse.model_validate(snippet) for snippet in snippets
    ]


@app.get(
    "/snippets/{snippet_id}",
    response_model=SnippetResponse,
    responses={404: {"model": ErrorResponse}, 410: {"model": ErrorResponse}},
)
def get_snippet_view(
    snippet_id: UUID,
    session: Session = Depends(get_db),
) -> SnippetResponse:
    """возвращает сниппет по идентификатору"""

    snippet = get_snippet_or_raise(session, snippet_id)
    return SnippetResponse.model_validate(snippet)


@app.get(
    "/snippets/{snippet_id}/raw",
    responses={404: {"model": ErrorResponse}, 410: {"model": ErrorResponse}},
    response_class=PlainTextResponse,
)
def get_raw_snippet_view(
    snippet_id: UUID,
    session: Session = Depends(get_db),
) -> PlainTextResponse:
    """возвращает raw-представление сниппета"""

    snippet = get_snippet_or_raise(session, snippet_id)
    return PlainTextResponse(content=snippet.content)


@app.delete(
    "/snippets/{snippet_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse}},
)
def delete_snippet_view(
    snippet_id: UUID,
    session: Session = Depends(get_db),
) -> Response:
    """удаляет сниппет по идентификатору"""

    delete_snippet_or_raise(session, snippet_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

import typing as t

from pydantic import BaseModel

from .base_error import BaseError


class ErrorResponse(BaseModel):
    """The body `exception_handler` sends for every `BaseError`."""

    detail: str


def error_responses(*errors: type[BaseError]) -> dict[int | str, dict[str, t.Any]]:
    """Describe these errors in the API docs, for a route's `responses` argument."""
    messages: dict[int, list[str]] = {}
    for error in errors:
        messages.setdefault(error.status, []).append(error.message)

    return {
        status: {"model": ErrorResponse, "description": " / ".join(texts)}
        for status, texts in messages.items()
    }

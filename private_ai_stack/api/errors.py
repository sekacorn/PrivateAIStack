from collections.abc import Mapping, Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette import status


class ErrorResponse(BaseModel):
    error: str
    message: str
    request_id: str
    trace_id: str | None = None
    details: Mapping[str, Any] = Field(default_factory=dict)


class AppError(Exception):
    def __init__(self, error: str, message: str, status_code: int = 400, details: Mapping[str, Any] | None = None) -> None:
        self.error = error
        self.message = message
        self.status_code = status_code
        self.details = details or {}


def _request_id(request: Request) -> str:
    return str(getattr(request.state, "request_id", "unknown"))


GENERIC_VALIDATION_MESSAGE = "Invalid value."


# Built-in pydantic error types whose message is filled in only from the schema
# (limits, lengths, expected values, patterns), never from the submitted value.
# Every other type keeps its "type" but gets the generic message: custom
# validator errors (value_error, assertion_error, PydanticCustomError types),
# and parsing errors whose message carries an "{error}" detail, can echo input.
_SAFE_MESSAGE_TYPES = frozenset(
    {
        "missing",
        "extra_forbidden",
        "string_type",
        "string_too_short",
        "string_too_long",
        "string_pattern_mismatch",
        "int_type",
        "int_parsing",
        "int_from_float",
        "float_type",
        "float_parsing",
        "bool_type",
        "bool_parsing",
        "greater_than",
        "greater_than_equal",
        "less_than",
        "less_than_equal",
        "multiple_of",
        "finite_number",
        "too_short",
        "too_long",
        "list_type",
        "dict_type",
        "model_type",
        "model_attributes_type",
        "literal_error",
        "enum",
        "none_required",
    }
)


def sanitized_validation_errors(errors: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Return each error's loc, msg and type only. Never input, ctx or url."""

    sanitized = []
    for error in errors:
        error_type = str(error.get("type", "value_error"))
        message = str(error.get("msg", "")) if error_type in _SAFE_MESSAGE_TYPES else GENERIC_VALIDATION_MESSAGE
        sanitized.append({"loc": list(error.get("loc", ())), "msg": message, "type": error_type})
    return sanitized


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                error=exc.error,
                message=exc.message,
                request_id=_request_id(request),
                trace_id=getattr(request.state, "trace_id", None),
                details=exc.details,
            ).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Only sanitized fields leave this handler, and nothing is logged here:
        # exc.errors() carries the submitted value in "input" (and sometimes "ctx").
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponse(
                error="validation_error",
                message="Request validation failed.",
                request_id=_request_id(request),
                trace_id=getattr(request.state, "trace_id", None),
                details={"errors": sanitized_validation_errors(exc.errors())},
            ).model_dump(),
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                error="internal_error",
                message="An internal error occurred. See operational logs for details.",
                request_id=_request_id(request),
                trace_id=getattr(request.state, "trace_id", None),
                details={"type": exc.__class__.__name__},
            ).model_dump(),
        )

from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from pydantic import Field, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

IN_MEMORY_DATABASE_URL = "memory://local"
"""A non-durable store for development and tests. Refused in production."""

# The development database the bundled Compose file creates. Its password is
# public, so production refuses any DSN that uses it (it is not a secret).
DEVELOPMENT_DATABASE_PASSWORD = "private_ai_stack"  # nosec B105 # noqa: S105
DEVELOPMENT_DATABASE_URL = f"postgresql://private_ai_stack:{DEVELOPMENT_DATABASE_PASSWORD}@postgres:5432/private_ai_stack"


def _uses_development_password(dsn: str) -> bool:
    try:
        password = urlparse(dsn).password
    except ValueError:
        return False
    return password is not None and unquote(password) == DEVELOPMENT_DATABASE_PASSWORD


class Settings(BaseSettings):
    """Runtime settings with explicit local-development and durability boundaries."""

    # hide_input_in_errors: a rejected setting may be a URL or DSN carrying a
    # password, and pydantic would otherwise copy the value into the error.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",
        populate_by_name=True,
        hide_input_in_errors=True,
    )

    app_name: str = "PrivateAIStack"
    environment: str = Field(default="development", validation_alias="PRIVATE_AI_STACK_ENVIRONMENT")
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_key: str | None = None

    database_url: str = DEVELOPMENT_DATABASE_URL
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "qwen2.5:3b"
    ollama_timeout_seconds: float = 120.0

    default_profile: str = "laptop-cpu"
    max_workers: int = 1
    max_agent_steps: int = 6
    task_timeout_seconds: float = 120.0
    review_timeout_seconds: float = 180.0
    allow_direct_ollama_fallback: bool = False

    otel_enabled: bool = False
    otel_endpoint: str | None = "http://otel-collector:4317"
    otel_service_name: str = "private-ai-stack"

    audit_dir: Path = Path("audit")
    reports_dir: Path = Path("reports")
    export_dir: Path = Path("exports")
    max_review_file_bytes: int = 250_000
    max_document_bytes: int = 1_000_000
    max_document_chunks: int = 1_000
    max_audit_record_bytes: int = 64_000
    max_request_id_chars: int = 128
    max_static_tool_output_bytes: int = 20_000
    allow_hosted_providers: bool = False

    embedding_dimensions: int = 64

    @field_validator("api_host", "ollama_model", "default_profile", "otel_service_name")
    @classmethod
    def validate_nonempty_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value

    @field_validator("api_port")
    @classmethod
    def validate_port(cls, value: int) -> int:
        if not 1 <= value <= 65535:
            raise ValueError("must be between 1 and 65535")
        return value

    @field_validator("max_workers", "max_agent_steps", "max_document_chunks")
    @classmethod
    def validate_positive_limits(cls, value: int) -> int:
        if not 1 <= value <= 1_000:
            raise ValueError("must be between 1 and 1000")
        return value

    @field_validator("ollama_timeout_seconds", "task_timeout_seconds", "review_timeout_seconds")
    @classmethod
    def validate_timeouts(cls, value: float) -> float:
        if not 0 < value <= 3_600:
            raise ValueError("must be greater than zero and at most 3600 seconds")
        return value

    @field_validator("max_review_file_bytes", "max_document_bytes", "max_audit_record_bytes", "max_static_tool_output_bytes")
    @classmethod
    def validate_byte_limits(cls, value: int) -> int:
        if not 1 <= value <= 50_000_000:
            raise ValueError("must be between 1 and 50000000 bytes")
        return value

    @field_validator("max_request_id_chars")
    @classmethod
    def validate_request_id_limit(cls, value: int) -> int:
        if not 8 <= value <= 512:
            raise ValueError("must be between 8 and 512")
        return value

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        if value == "memory://local":
            return value
        parsed = urlparse(value)
        if parsed.scheme not in {"postgres", "postgresql"} or not parsed.hostname or not parsed.path.strip("/"):
            raise ValueError("must be memory://local or a PostgreSQL DSN with host and database name")
        return value

    @field_validator("ollama_base_url", "otel_endpoint")
    @classmethod
    def validate_http_url(cls, value: str | None) -> str | None:
        if value is None:
            return value
        # One rule for every configured URL: no credentials, no query string,
        # no fragment. The HTTP client logs each request URL, and the Ollama
        # URL is handed on to Forge. Messages never repeat the URL.
        try:
            parsed = urlparse(value)
            has_credentials = parsed.username is not None or parsed.password is not None
        except ValueError:
            raise ValueError("must be an absolute HTTP(S) URL") from None
        if has_credentials or "@" in parsed.netloc:
            raise ValueError("must not contain credentials (user:password@host); configure authentication outside the URL")
        if "?" in value:
            raise ValueError("must not contain a query string")
        if "#" in value:
            raise ValueError("must not contain a fragment")
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("must be an absolute HTTP(S) URL")
        return value.rstrip("/")

    @field_validator("api_key", mode="before")
    @classmethod
    def normalize_api_key(cls, value: object) -> str | None:
        if value is None:
            return None
        normalized = str(value).strip()
        if not normalized:
            return None
        if len(normalized) < 16:
            raise ValueError("must contain at least 16 characters when enabled")
        return normalized

    @field_validator("embedding_dimensions")
    @classmethod
    def validate_embedding_dimensions(cls, value: int) -> int:
        if not 8 <= value <= 4_096:
            raise ValueError("embedding_dimensions must be between 8 and 4096")
        return value

    @model_validator(mode="after")
    def validate_environment_requirements(self) -> "Settings":
        if self.environment not in {"development", "test", "production"}:
            raise ValueError("environment must be development, test, or production")
        if self.environment == "production" and self.api_key is None:
            raise ValueError("api_key is required when environment is production")
        # Messages never repeat the DSN or any part of it.
        if self.environment == "production" and "database_url" not in self.model_fields_set:
            raise ValueError(
                "DATABASE_URL must be set when environment is production; the built-in development database URL is not allowed"
            )
        if self.environment == "production" and self.database_url == IN_MEMORY_DATABASE_URL:
            raise ValueError(
                "DATABASE_URL memory://local is a non-durable in-memory store, which is not allowed "
                "when environment is production; set DATABASE_URL to a PostgreSQL database"
            )
        if self.environment == "production" and _uses_development_password(self.database_url):
            raise ValueError(
                "DATABASE_URL uses the built-in development password, which is not allowed "
                "when environment is production; set DATABASE_URL with a password of your own"
            )
        return self


class SettingsError(ValueError):
    """Settings could not be loaded.

    Carries only sanitized details: each problem's field location and
    message, never an input value. The pydantic ValidationError it replaces is
    not attached (``__cause__`` and ``__context__`` are both None), because
    that error keeps the raw inputs, which can include the DSN and the API key.
    """

    def __init__(self, details: tuple[tuple[str, str], ...]) -> None:
        self.details = details
        lines = "\n".join(f"  {location}: {message}" for location, message in details)
        super().__init__(f"Invalid settings ({len(details)} problem{'s' if len(details) != 1 else ''}):\n{lines}")


def _sanitized_details(error: ValidationError) -> tuple[tuple[str, str], ...]:
    details = []
    for item in error.errors(include_input=False, include_url=False, include_context=False):
        location = ".".join(str(part) for part in item["loc"]) or "settings"
        details.append((location, str(item["msg"])))
    return tuple(details)


def load_settings(**overrides: Any) -> Settings:
    """Build Settings, raising SettingsError (a ValueError) instead of pydantic's ValidationError."""

    details: tuple[tuple[str, str], ...] = ()
    try:
        return Settings(**overrides)
    except ValidationError as error:
        details = _sanitized_details(error)
    # Raised outside the except block on purpose: raising inside it, even with
    # "from None", would still set __context__ to the ValidationError.
    raise SettingsError(details)


@lru_cache
def get_settings() -> Settings:
    settings = load_settings()
    settings.audit_dir.mkdir(parents=True, exist_ok=True)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    return settings

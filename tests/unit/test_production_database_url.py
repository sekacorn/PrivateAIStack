"""Production refuses an unset DATABASE_URL and the built-in development password.

All offline: the database layer is replaced with no-ops, so nothing connects.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from private_ai_stack.api.app import create_app
from private_ai_stack.config.settings import (
    DEVELOPMENT_DATABASE_PASSWORD,
    DEVELOPMENT_DATABASE_URL,
    Settings,
    SettingsError,
    get_settings,
)

API_KEY = "0123456789abcdef"
CUSTOM_PASSWORD = "s3cret-Operator-Chosen-pw"  # noqa: S105 - test value
CUSTOM_DSN = f"postgresql://app_user:{CUSTOM_PASSWORD}@db.internal.test:5432/private_ai_stack"
SETTING_ENV = ("DATABASE_URL", "PRIVATE_AI_STACK_ENVIRONMENT", "API_KEY")


@pytest.fixture(autouse=True)
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # No stray settings from the caller's shell or a local .env file.
    for name in SETTING_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUDIT_DIR", str(tmp_path / "audit"))
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "reports"))
    monkeypatch.setenv("EXPORT_DIR", str(tmp_path / "exports"))

    async def no_database(*_: object) -> None:
        return None

    monkeypatch.setattr("private_ai_stack.api.app.MemoryStore.initialize", no_database)
    monkeypatch.setattr("private_ai_stack.api.app.MemoryStore.close", no_database)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _start_app() -> int:
    with TestClient(create_app()) as client:
        return client.get("/health").status_code


def _assert_no_secret(error: ValidationError, *secrets: str) -> None:
    # str(error) is the text the API startup and the CLI show. The structured
    # form is checked without "input", the raw values pydantic always attaches
    # for programmatic use.
    for text in (str(error), repr(error.errors(include_input=False)), error.json(include_input=False)):
        for secret in secrets:
            assert secret not in text


def test_production_with_unset_database_url_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", "production")
    monkeypatch.setenv("API_KEY", API_KEY)
    with pytest.raises(ValidationError, match="DATABASE_URL must be set when environment is production"):
        Settings()
    with pytest.raises(SettingsError):
        _start_app()


def test_production_with_default_dsn_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", "production")
    monkeypatch.setenv("API_KEY", API_KEY)
    monkeypatch.setenv("DATABASE_URL", DEVELOPMENT_DATABASE_URL)
    with pytest.raises(ValidationError, match="built-in development password"):
        Settings()
    with pytest.raises(SettingsError):
        _start_app()


@pytest.mark.parametrize(
    "dsn",
    [
        # The built-in password with another user, host or database is still refused,
        # and so is a percent-encoded spelling of it.
        "postgresql://someone:private_ai_stack@db.internal.test:5432/app",
        "postgres://private_ai_stack:%70rivate_ai_stack@db.internal.test/app",
    ],
)
def test_production_refuses_the_development_password_anywhere(dsn: str) -> None:
    with pytest.raises(ValidationError, match="built-in development password"):
        Settings(environment="production", api_key=API_KEY, database_url=dsn)


def test_production_with_custom_dsn_starts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", "production")
    monkeypatch.setenv("API_KEY", API_KEY)
    monkeypatch.setenv("DATABASE_URL", CUSTOM_DSN)
    settings = Settings()
    assert settings.environment == "production"
    assert settings.database_url == CUSTOM_DSN
    assert _start_app() == 200


def test_development_with_default_dsn_starts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", "development")
    settings = Settings()
    assert settings.database_url == DEVELOPMENT_DATABASE_URL
    explicit = Settings(database_url=DEVELOPMENT_DATABASE_URL)
    assert explicit.database_url == DEVELOPMENT_DATABASE_URL
    assert _start_app() == 200


def test_default_environment_with_default_dsn_starts() -> None:
    # Nothing set at all: development, as before this change.
    settings = Settings()
    assert settings.environment == "development"
    assert settings.database_url == DEVELOPMENT_DATABASE_URL
    assert _start_app() == 200


def test_error_text_contains_no_password_or_dsn(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", "production")
    monkeypatch.setenv("API_KEY", API_KEY)

    with pytest.raises(ValidationError) as unset:
        Settings()
    _assert_no_secret(unset.value, DEVELOPMENT_DATABASE_PASSWORD, DEVELOPMENT_DATABASE_URL)

    monkeypatch.setenv("DATABASE_URL", DEVELOPMENT_DATABASE_URL)
    with pytest.raises(ValidationError) as default:
        Settings()
    _assert_no_secret(default.value, DEVELOPMENT_DATABASE_PASSWORD, DEVELOPMENT_DATABASE_URL)

    # A different production failure must not echo the operator's own DSN either.
    monkeypatch.delenv("API_KEY")
    monkeypatch.setenv("DATABASE_URL", CUSTOM_DSN)
    with pytest.raises(ValidationError) as missing_key:
        Settings()
    _assert_no_secret(missing_key.value, CUSTOM_PASSWORD, CUSTOM_DSN)

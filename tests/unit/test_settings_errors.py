"""Settings loading raises SettingsError, which never carries raw input values.

pydantic's ValidationError keeps every input (``errors()[i]["input"]``), which
for settings can be the DSN and the API key. load_settings() replaces it with a
SettingsError that holds only field locations and messages, and the original
error is reachable neither through __cause__ nor through __context__.
"""

import io
import logging
import traceback
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from private_ai_stack.config.settings import (
    DEVELOPMENT_DATABASE_URL,
    Settings,
    SettingsError,
    get_settings,
    load_settings,
)

API_KEY = "Planted-Api-Key-0123456789"
SHORT_KEY = "Planted-Short1"  # 14 characters: rejected, and it is the input pydantic would keep
DSN_PASSWORD = "Planted-Db-Password-42"  # noqa: S105 - test value
SECRET_DSN = f"mysql://app:{DSN_PASSWORD}@db.internal.test/app"  # rejected scheme
SECRETS = (API_KEY, SHORT_KEY, DSN_PASSWORD, SECRET_DSN, DEVELOPMENT_DATABASE_URL, "private_ai_stack:")

# Each case makes pydantic keep at least one secret as an input value.
CASES: dict[str, dict[str, Any]] = {
    "field error on database_url": {"database_url": SECRET_DSN, "api_key": API_KEY},
    "field error on api_key": {"api_key": SHORT_KEY, "database_url": SECRET_DSN.replace("mysql", "postgresql")},
    "model error with DSN and key in input": {
        "environment": "production",
        "api_key": API_KEY,
        "database_url": DEVELOPMENT_DATABASE_URL,
    },
}


@pytest.fixture(autouse=True)
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in ("DATABASE_URL", "PRIVATE_AI_STACK_ENVIRONMENT", "API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _raise(overrides: dict[str, Any]) -> SettingsError:
    with pytest.raises(SettingsError) as raised:
        load_settings(**overrides)
    return raised.value


def _assert_clean(text: str) -> None:
    for secret in SECRETS:
        assert secret not in text, secret


@pytest.mark.parametrize("case", sorted(CASES))
def test_pydantic_would_keep_the_secret(case: str) -> None:
    # Guards the test itself: each case really does put a secret in pydantic's inputs.
    with pytest.raises(ValidationError) as raised:
        Settings(**CASES[case])
    assert any(secret in repr(raised.value.errors()) for secret in SECRETS)


@pytest.mark.parametrize("case", sorted(CASES))
def test_error_holds_only_locations_and_messages(case: str) -> None:
    error = _raise(CASES[case])
    assert isinstance(error, ValueError)
    assert error.details
    for location, message in error.details:
        assert isinstance(location, str) and isinstance(message, str)
    _assert_clean(str(error))
    _assert_clean(repr(error))
    _assert_clean(repr(error.details))
    _assert_clean(repr(error.args))


@pytest.mark.parametrize("case", sorted(CASES))
def test_original_error_is_not_reachable(case: str) -> None:
    error = _raise(CASES[case])
    assert error.__cause__ is None
    assert error.__context__ is None
    # Nor through the traceback's frames.
    tb = error.__traceback__
    while tb is not None:
        assert not any(isinstance(value, ValidationError) for value in tb.tb_frame.f_locals.values())
        tb = tb.tb_next


@pytest.mark.parametrize("case", sorted(CASES))
def test_formatted_and_logged_tracebacks_are_clean(case: str) -> None:
    error = _raise(CASES[case])
    formatted = "".join(traceback.format_exception(error))
    assert "SettingsError" in formatted
    assert "ValidationError" not in formatted
    assert "During handling of the above exception" not in formatted
    _assert_clean(formatted)

    stream = io.StringIO()
    logger = logging.getLogger("test_settings_errors")
    handler = logging.StreamHandler(stream)
    logger.addHandler(handler)
    try:
        try:
            load_settings(**CASES[case])
        except ValueError:
            logger.exception("settings failed")
    finally:
        logger.removeHandler(handler)
    logged = stream.getvalue()
    assert "settings failed" in logged and "SettingsError" in logged
    assert "ValidationError" not in logged
    _assert_clean(logged)


def test_details_name_the_failing_field() -> None:
    error = _raise(CASES["field error on database_url"])
    assert [location for location, _ in error.details] == ["database_url"]
    assert "PostgreSQL DSN" in error.details[0][1]
    error = _raise(CASES["model error with DSN and key in input"])
    assert error.details[0][0] == "settings"
    assert "built-in development password" in error.details[0][1]


def test_get_settings_raises_settings_error_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", SECRET_DSN)
    monkeypatch.setenv("API_KEY", API_KEY)
    with pytest.raises(SettingsError) as raised:
        get_settings()
    assert raised.value.__context__ is None
    _assert_clean(str(raised.value))
    _assert_clean("".join(traceback.format_exception(raised.value)))


def test_valid_settings_load_unchanged() -> None:
    settings = load_settings(database_url="memory://local")
    assert settings.environment == "development"
    assert settings.database_url == "memory://local"


def test_existing_except_value_error_still_catches_it() -> None:
    try:
        load_settings(database_url=SECRET_DSN)
    except ValueError as caught:
        assert isinstance(caught, SettingsError)
    else:  # pragma: no cover - the call above must fail
        pytest.fail("load_settings accepted an invalid DSN")

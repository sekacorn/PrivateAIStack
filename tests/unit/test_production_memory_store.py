"""Production refuses the non-durable memory://local store; development and test keep it."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from private_ai_stack.api.app import create_app
from private_ai_stack.config.settings import (
    IN_MEMORY_DATABASE_URL,
    Settings,
    SettingsError,
    get_settings,
    load_settings,
)

API_KEY = "Planted-Api-Key-0123456789"


@pytest.fixture(autouse=True)
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    for name in ("DATABASE_URL", "PRIVATE_AI_STACK_ENVIRONMENT", "API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AUDIT_DIR", str(tmp_path / "audit"))
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "reports"))
    monkeypatch.setenv("EXPORT_DIR", str(tmp_path / "exports"))
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_production_refuses_memory_store(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValidationError, match="non-durable in-memory store"):
        Settings(environment="production", api_key=API_KEY, database_url=IN_MEMORY_DATABASE_URL)
    with pytest.raises(SettingsError) as raised:
        load_settings(environment="production", api_key=API_KEY, database_url=IN_MEMORY_DATABASE_URL)
    assert "non-durable in-memory store" in str(raised.value)
    assert "set DATABASE_URL to a PostgreSQL database" in str(raised.value)
    assert API_KEY not in str(raised.value) and API_KEY not in repr(raised.value.details)

    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", "production")
    monkeypatch.setenv("API_KEY", API_KEY)
    monkeypatch.setenv("DATABASE_URL", IN_MEMORY_DATABASE_URL)
    with pytest.raises(SettingsError, match="non-durable in-memory store"):
        with TestClient(create_app()):
            pass


@pytest.mark.parametrize("environment", ["development", "test"])
def test_memory_store_still_works_outside_production(monkeypatch: pytest.MonkeyPatch, environment: str) -> None:
    settings = load_settings(environment=environment, database_url=IN_MEMORY_DATABASE_URL)
    assert settings.database_url == IN_MEMORY_DATABASE_URL

    monkeypatch.setenv("PRIVATE_AI_STACK_ENVIRONMENT", environment)
    monkeypatch.setenv("DATABASE_URL", IN_MEMORY_DATABASE_URL)
    with TestClient(create_app()) as client:
        assert client.get("/health").status_code == 200

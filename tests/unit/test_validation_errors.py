"""422 responses carry only loc, msg and type: never the submitted input, ctx or url.

Offline: the app runs on the in-memory store, and the probe route below is
added to a test app only.
"""

import logging
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, field_validator
from pydantic_core import PydanticCustomError

from private_ai_stack.api.app import create_app
from private_ai_stack.api.errors import GENERIC_VALIDATION_MESSAGE, sanitized_validation_errors
from private_ai_stack.config.settings import get_settings

API_KEY_SECRET = "psk_live_0123456789abcdefPLANTEDsecret"  # noqa: S105 - test value, API-key shaped
DSN_PASSWORD = "Planted-Db-Pw-9f8e7d"  # noqa: S105 - test value
DSN_SECRET = f"postgresql://admin:{DSN_PASSWORD}@db.internal.test:5432/prod"
SECRETS = (API_KEY_SECRET, DSN_PASSWORD, DSN_SECRET, "PLANTEDsecret", "Planted-Db-Pw")


class Inner(BaseModel):
    port: int
    token: str = Field(max_length=8)


class Probe(BaseModel):
    name: str = Field(max_length=8)
    count: int
    dsn: str
    tag: str = "ok"
    inner: Inner

    @field_validator("dsn")
    @classmethod
    def reject_dsn(cls, value: str) -> str:
        # A careless validator that echoes the value: the handler must not pass it on.
        raise ValueError(f"cannot use {value}")

    @field_validator("tag")
    @classmethod
    def reject_tag(cls, value: str) -> str:
        if value != "ok":
            raise PydanticCustomError("tag_rejected", "tag {tag} is not allowed", {"tag": value})
        return value


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    for name in ("API_KEY", "PRIVATE_AI_STACK_ENVIRONMENT"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DATABASE_URL", "memory://local")
    monkeypatch.setenv("AUDIT_DIR", str(tmp_path / "audit"))
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "reports"))
    monkeypatch.setenv("EXPORT_DIR", str(tmp_path / "exports"))
    get_settings.cache_clear()
    app = create_app()

    @app.post("/test-validation")
    async def probe(body: Probe) -> dict[str, str]:
        return {"name": body.name}

    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def _assert_no_secret(text: str) -> None:
    for secret in SECRETS:
        assert secret not in text, secret


def _errors(response: Any) -> dict[tuple[Any, ...], dict[str, Any]]:
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "validation_error"
    errors = body["details"]["errors"]
    for error in errors:
        assert set(error) == {"loc", "msg", "type"}
    return {tuple(error["loc"]): error for error in errors}


SECRET_BODY = {
    "name": API_KEY_SECRET,  # string field, too long
    "count": DSN_SECRET,  # number field, not an integer
    "dsn": DSN_SECRET,  # custom validator (value_error) that echoes the value
    "tag": API_KEY_SECRET,  # custom PydanticCustomError type that echoes the value
    "inner": {"port": API_KEY_SECRET, "token": {"nested": DSN_SECRET}},  # nested model
}


def test_secrets_never_leave_in_body_or_logs(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    response = client.post("/test-validation", json=SECRET_BODY)
    errors = _errors(response)
    _assert_no_secret(response.text)
    _assert_no_secret(caplog.text)
    for record in caplog.records:
        _assert_no_secret(repr(record.args))

    expected_types = {
        ("body", "name"): "string_too_long",
        ("body", "count"): "int_parsing",
        ("body", "dsn"): "value_error",
        ("body", "tag"): "tag_rejected",
        ("body", "inner", "port"): "int_parsing",
        ("body", "inner", "token"): "string_type",
    }
    assert {loc: error["type"] for loc, error in errors.items()} == expected_types
    # Built-in messages come from the schema and stay; custom ones are replaced.
    assert errors[("body", "name")]["msg"] == "String should have at most 8 characters"
    assert errors[("body", "count")]["msg"].startswith("Input should be a valid integer")
    assert errors[("body", "inner", "token")]["msg"] == "Input should be a valid string"
    assert errors[("body", "dsn")]["msg"] == GENERIC_VALIDATION_MESSAGE
    assert errors[("body", "tag")]["msg"] == GENERIC_VALIDATION_MESSAGE


def test_shipped_route_number_field(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    response = client.post("/v1/knowledge/search", json={"query": "audit", "limit": API_KEY_SECRET})
    errors = _errors(response)
    assert errors[("body", "limit")]["type"] == "int_parsing"
    _assert_no_secret(response.text)
    _assert_no_secret(caplog.text)


def test_shipped_route_string_field(client: TestClient) -> None:
    response = client.post("/v1/tasks", json={"goal": "", "actor": API_KEY_SECRET * 10})
    errors = _errors(response)
    assert errors[("body", "goal")]["type"] == "string_too_short"
    assert errors[("body", "actor")]["type"] == "string_too_long"
    _assert_no_secret(response.text)


def test_invalid_json_body_does_not_echo_it(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    raw = '{"name": "' + API_KEY_SECRET + '", "dsn": "' + DSN_SECRET + '",'  # truncated JSON
    response = client.post("/test-validation", content=raw, headers={"content-type": "application/json"})
    errors = _errors(response)
    assert [error["type"] for error in errors.values()] == ["json_invalid"]
    assert next(iter(errors.values()))["msg"] == GENERIC_VALIDATION_MESSAGE
    _assert_no_secret(response.text)
    _assert_no_secret(caplog.text)


def test_sanitizer_drops_input_ctx_and_url() -> None:
    raw = [
        {
            "type": "value_error",
            "loc": ("body", "x"),
            "msg": f"Value error, {DSN_SECRET}",
            "input": DSN_SECRET,
            "ctx": {"error": ValueError(DSN_SECRET)},
            "url": "https://errors.pydantic.dev/2/v/value_error",
        },
        {"type": "missing", "loc": ("body", "y"), "msg": "Field required", "input": {"k": API_KEY_SECRET}},
    ]
    assert sanitized_validation_errors(raw) == [
        {"loc": ["body", "x"], "msg": GENERIC_VALIDATION_MESSAGE, "type": "value_error"},
        {"loc": ["body", "y"], "msg": "Field required", "type": "missing"},
    ]

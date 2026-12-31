"""Unit checks for API contracts and a FastAPI round trip."""

import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest
from albus.backend.schemas import agents, auth, users
from fastapi import FastAPI
from pydantic import ValidationError


def test_openapi():
    for domain in (auth, users, agents):
        for name in domain.__all__:
            schema = getattr(domain, name)
            assert schema.model_json_schema()["title"] == name


def test_credentials():
    credentials = {"email": "ada@example.org", "password": "  keep spaces  "}
    request = auth.LoginRequest(**credentials)
    assert request.password.get_secret_value() == credentials["password"]
    assert credentials["password"] not in request.model_dump_json()
    with pytest.raises(ValidationError):
        auth.RegisterRequest(**credentials, is_superuser=True)
    with pytest.raises(ValidationError):
        auth.RegisterRequest(email=credentials["email"], password="short")
    assert auth.LoginRequest(email=credentials["email"], password="old")
    with pytest.raises(ValidationError):
        auth.LoginRequest(email="invalid", password="abc")


def test_patch():
    assert users.UserUpdateRequest(full_name=None).changes() == {"full_name": None}
    assert users.UserPreferencesUpdateRequest(memory_enabled=False).changes() == {
        "memory_enabled": False
    }
    assert users.UserPreferencesUpdateRequest(timezone="Asia/Kolkata")
    assert agents.ToolUpdateRequest(provider=None).changes() == {"provider": None}
    for model, data in [
        (users.UserUpdateRequest, {}),
        (users.UserUpdateRequest, {"is_active": True}),
        (users.UserPreferencesUpdateRequest, {"timezone": None}),
        (users.UserPreferencesUpdateRequest, {"timezone": "invalid/timezone"}),
        (agents.ToolUpdateRequest, {"status": None}),
        (agents.ToolUpdateRequest, {"is_builtin": True}),
        (agents.CatalogFilterRequest, {"kind": "invalid"}),
    ]:
        with pytest.raises(ValidationError):
            model(**data)


def test_keys():
    future = datetime.now(UTC) + timedelta(days=1)
    assert users.APIKeyCreateRequest(name="test", expires_at=future)
    for invalid in (future.replace(tzinfo=None), future - timedelta(days=2)):
        with pytest.raises(ValidationError):
            users.APIKeyCreateRequest(name="test", expires_at=invalid)


def test_fastapi():
    app = FastAPI()

    @app.post("/login", response_model=auth.LoginResponse)
    async def example(payload: auth.LoginRequest):
        now = datetime.now(UTC)
        return {
            "access_token": "example",
            "expires_in": 60,
            "user": {
                "id": uuid4(),
                "username": None,
                "full_name": None,
                "avatar_url": None,
                "email": payload.email,
                "created_at": now,
                "updated_at": now,
                "email_verified_at": None,
                "is_active": True,
                "is_superuser": True,
                "hashed_password": "private",
            },
        }

    assert "/login" in app.openapi()["paths"]

    async def exercise():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.post(
                "/login", json={"email": "ada@example.org", "password": "demo"}
            )
            assert response.status_code == 200
            assert response.json()["access_token"] == "example"
            assert (
                "hashed_password" not in response.text
                and "is_superuser" not in response.text
            )

    asyncio.run(exercise())

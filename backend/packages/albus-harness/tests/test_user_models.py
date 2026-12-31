"""Run against a disposable PostgreSQL database using an asyncpg URL."""

import asyncio
import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from albus.backend.database import Base
from albus.backend.database.models import (
    TokenPurpose,
    UserActionToken,
    UserAPIKey,
    UserIdentity,
    UserMixin,
    UserPassword,
    UserPreferences,
    Users,
    UserSession,
)
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError, InvalidRequestError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, undefer


class AppBase(DeclarativeBase):
    pass


class Employee(UserMixin, AppBase):
    __tablename__ = "employees"
    department: Mapped[str]


def test_registry_isolation():
    assert set(AppBase.metadata.tables) == {"employees"}
    assert "employees" not in Base.metadata.tables
    assert Employee.id.property.columns[0] is not Users.id.property.columns[0]


def test_postgres():
    url = os.getenv("ALBUS_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set ALBUS_TEST_DATABASE_URL to run PostgreSQL integration tests")
    asyncio.run(run_checks(url))


async def run_checks(url):
    engine = create_async_engine(url)
    schema = "albus_test_" + uuid4().hex
    try:
        async with engine.connect() as conn, conn.begin():
            await conn.execute(text(f"CREATE SCHEMA {schema}"))
            await conn.execute(text(f"SET LOCAL search_path TO {schema}"))
            await conn.run_sync(Base.metadata.create_all)
            await conn.run_sync(AppBase.metadata.create_all)
            async with AsyncSession(conn) as session:
                await check_accounts(session)
            await conn.rollback()
    finally:
        await engine.dispose()


async def check_accounts(session):
    now = datetime.now(UTC)
    expiration = now + timedelta(days=1)
    user = Users(
        email="Ada@example.org",
        username="Ada",
        password=UserPassword(hashed_password="test-only"),
        preferences=UserPreferences(default_agent="albus_lead"),
        identities=[UserIdentity(issuer="https://id.example.org", subject="123")],
        sessions=[UserSession(token_digest=b"s" * 32, expires_at=expiration)],
        api_keys=[
            UserAPIKey(
                name="test",
                key_prefix="demo",
                token_digest=b"k" * 32,
                expires_at=expiration,
            )
        ],
        tokens=[
            UserActionToken(
                email_at_issue="Ada@example.org",
                purpose=TokenPurpose.VERIFY_EMAIL,
                token_digest=b"t" * 32,
                expires_at=expiration,
            )
        ],
    )
    other = Users(email="other@example.org")
    employee = Employee(email=user.email, department="AI")
    session.add_all([user, other, employee])
    await session.flush()
    assert user.is_active and not user.is_superuser and user.created_at.tzinfo
    assert user.preferences.timezone == "UTC" and not user.preferences.memory_enabled
    assert employee.id != user.id
    uid = user.id
    other_id = other.id
    for record in (
        Users(email="ADA@example.org"),
        Users(email="b@example.org", username="ADA"),
        Users(email="bad email"),
        Users(email="c@example.org", deleted_at=now),
        Employee(email="ada@example.org", department="IT"),
        UserIdentity(user_id=other_id, issuer="https://id.example.org", subject="123"),
        UserSession(user_id=uid, token_digest=b"x", expires_at=expiration),
        UserSession(
            user_id=uid, token_digest=b"x" * 32, expires_at=now - timedelta(days=1)
        ),
        UserPreferences(user_id=uuid4()),
    ):
        with pytest.raises(IntegrityError):
            async with session.begin_nested():
                session.add(record)
                await session.flush()
    session.expunge_all()
    loaded = await session.get(Users, uid)
    with pytest.raises(InvalidRequestError):
        _ = loaded.sessions
    password = await session.get(UserPassword, uid)
    with pytest.raises(InvalidRequestError):
        _ = password.hashed_password
    explicit = await session.scalar(
        select(UserPassword).options(undefer(UserPassword.hashed_password))
    )
    assert explicit.hashed_password == "test-only"
    await session.delete(loaded)
    await session.flush()
    for model in (
        UserPassword,
        UserIdentity,
        UserPreferences,
        UserSession,
        UserActionToken,
        UserAPIKey,
    ):
        assert await session.scalar(select(func.count()).select_from(model)) == 0
    assert await session.get(Users, other_id)


def test_import_paths_share_mappers():
    from albus.backend.database import models
    from albus.backend.database.models import user, users
    from sqlalchemy.orm import configure_mappers

    configure_mappers()
    for name in user.__all__:
        assert getattr(models, name) is getattr(user, name) is getattr(users, name)
    tables = [
        Users,
        UserPassword,
        UserIdentity,
        UserPreferences,
        UserSession,
        UserActionToken,
        UserAPIKey,
    ]
    assert len({model.__module__ for model in tables}) == 7

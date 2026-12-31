# Albus Database

`albus.backend.database` defines the PostgreSQL schema shared by Albus applications. It provides a SQLAlchemy 2.x declarative base, reusable column definitions and typed ORM models. The current release covers user accounts, sign-in records and preferences.

Importing the package opens no database connections. The host application configures the engine and session factory, controls transactions and runs migrations.

## Create and retrieve an account

The following functions accept an application-managed `AsyncSession`. Call them inside a transaction, such as `async with session.begin():`. Flushing assigns the UUID while leaving the commit decision to the caller.

```python
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from albus.backend.database.models import UserPreferences, Users


async def create_account(session: AsyncSession, email: str) -> UUID:
    account = Users(
        email=email,
        preferences=UserPreferences(
            timezone="Asia/Kolkata",
            default_agent="albus_lead",
        ),
    )
    session.add(account)
    await session.flush()
    return account.id


async def load_account(session: AsyncSession, user_id: UUID) -> Users | None:
    query = (
        select(Users)
        .where(Users.id == user_id)
        .options(selectinload(Users.preferences))
    )
    return await session.scalar(query)
```

Relationships use `lazy="raise"`. Request the relationships a query needs, as shown for preferences. A missing preferences row yields `None`. Account creation alone does not enroll a password or link an external identity.

## Package guide

| Module | Responsibility |
| --- | --- |
| [base.py](base.py) | Defines `Base` and the naming convention for keys, indexes and constraints. |
| [types.py](types.py) | Defines reusable `Annotated` column templates for use inside `Mapped`. |
| [models](models/__init__.py) | Exports the public models and registers the table mappings on import. |
| [models/users](models/users/__init__.py) | Groups account tables and the public `UserMixin`. Each table has its own module. |
| [models/user](models/user/__init__.py) | Preserves earlier singular imports. Use `models.users` for new code. |

### User tables

| Model | PostgreSQL table | Purpose |
| --- | --- | --- |
| [Users](models/users/account.py) | `users` | Account identity, verification, access flags and lifecycle timestamps |
| [UserPassword](models/users/password.py) | `user_passwords` | Optional local credential and failed sign-in counters |
| [UserIdentity](models/users/identity.py) | `user_identities` | External identities keyed by issuer and subject |
| [UserSession](models/users/session.py) | `user_sessions` | Authenticated device sessions and refresh-token digests |
| [UserActionToken](models/users/action_token.py) | `user_action_tokens` | Email verification and password reset records |
| [UserAPIKey](models/users/api_key.py) | `user_api_keys` | Personal API access, scopes, expiry and revocation |
| [UserPreferences](models/users/preferences.py) | `user_preferences` | Locale, time zone, agent, model profile and memory preferences |

A user can have one password row, one preferences row and multiple records in each remaining child table. `Users.sessions` tracks sign-ins. Chat history belongs to a separate domain.

## Extend the schema

### Add a profile to an existing Albus account

Use a profile table when an application needs additional attributes and wants to retain the built-in account relationships. The foreign key doubles as the primary key, limiting each account to one profile.

```python
from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from albus.backend.database import Base
from albus.backend.database.models import Users
from albus.backend.database.types import CreatedAt, String128, UpdatedAt


class EmployeeProfile(Base):
    __tablename__ = "employee_profiles"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(Users.id, ondelete="CASCADE"), primary_key=True
    )
    department: Mapped[String128 | None]
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]
```

### Define an independent account table

Use [UserMixin](models/users/mixins.py) when the consuming application owns its account schema. It supplies the account columns and constraints, including case-insensitive uniqueness for email and username.

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from albus.backend.database.models.users import UserMixin
from albus.backend.database.types import String64


class ApplicationBase(DeclarativeBase):
    pass


class Employee(UserMixin, ApplicationBase):
    __tablename__ = "employees"

    employee_id: Mapped[String64] = mapped_column(unique=True)
```

This example registers `employees` in `ApplicationBase.metadata`. The six built-in child tables still reference `users.id`. Define the relationships and migrations for the independent account separately.

## Column conventions

| Alias | Behavior |
| --- | --- |
| `UUIDPrimaryKey` | SQLAlchemy generates a UUID on insert. |
| `TimestampTZ` | Time zone-aware timestamp without an automatic default. |
| `CreatedAt` | Timestamp with a database default of `now()`. |
| `UpdatedAt` | Same insert default plus SQLAlchemy's `onupdate` expression. Direct SQL writers must maintain this field themselves. |
| `EmailAddress` | String up to 320 characters. The application validates the email format. |
| `String64`, `String128`, `String255` | Bounded strings with the indicated maximum lengths. |

Use `Mapped[T | None]` for nullable fields. Keep foreign keys, indexes and domain-specific constraints alongside their models. Give each check constraint an explicit name because the shared naming convention includes `constraint_name`.

## Migrations

The host application maintains Alembic revisions. In its Alembic `env.py`, import all mapped domains before autogeneration so Alembic sees the complete metadata.

```python
from albus.backend.database import Base
from albus.backend.database import models  # noqa: F401

target_metadata = Base.metadata
```

Import application-defined tables such as `EmployeeProfile` there as well. Review generated revisions for unintended drops, foreign-key delete behavior and the unique indexes on `lower(email)` and `lower(username)`.

Soft deletion requires setting `is_active=False` alongside `deleted_at`. The account retains its identifiers and child records. The service must handle credential revocation. Physical deletion cascades to all six built-in child tables.

## Tests

Run from `backend/packages/albus-backend/` with the package dependencies and pytest installed in the active Python environment.

```bash
PYTHONPATH=src python -m pytest -q tests/test_user_models.py
```

For the integration test, set `ALBUS_TEST_DATABASE_URL` to a dedicated `postgresql+asyncpg` database where the test role can create schemas. The test creates a temporary schema inside a transaction and rolls it back. Without the variable, pytest skips the PostgreSQL test and runs the mapping checks.

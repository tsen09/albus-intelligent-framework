# Albus API schemas

Pydantic v2 contracts for the Albus backend. Routers validate requests with these models and declare a response model for each endpoint. Services handle permissions, transactions, credentials and model selection. The schemas import no SQLAlchemy models.

## Install

Merge the archive into `backend/packages/albus-backend/`. From that package directory run the following commands with Python 3.13 or later.

```bash
uv add 'pydantic[email]>=2.10,<3' tzdata
uv add --dev pytest httpx
uv run python -m pytest -q tests/schemas
```

The email extra installs email-validator. Time zone validation uses zoneinfo and falls back to tzdata when system data is unavailable. FastAPI is already a dependency of albus-backend.

## Import by domain

| Import path under `albus.backend.schemas` | Contracts |
| --- | --- |
| Package root | BaseRequest, BaseResponse, PatchRequest, PageRequest, PageResponse, ErrorResponse, MessageResponse |
| `auth` | Login, registration, email verification, password recovery and change, token refresh |
| `users` | Account provisioning, owner and public profiles, preference updates, sessions and API keys |
| `agents` | Subagent and tool administration, assignments and public catalog cards |

### JSON login

```python
from albus.backend.schemas.auth import LoginRequest, LoginResponse
from albus.backend.schemas.users import UserResponse


def login_result(account, access_token: str, lifetime_seconds: int) -> LoginResponse:
    return LoginResponse(
        access_token=access_token,
        expires_in=lifetime_seconds,
        user=UserResponse.model_validate(account),
    )
```

A FastAPI route accepting `payload: LoginRequest` expects JSON email and password fields. Send the supplied password to the credential service using `payload.password.get_secret_value()`. A login accepts existing nonempty passwords. New passwords use the configurable project convention of 12–128 characters in constraints.py. Whitespace is preserved.

Login and refresh responses support an optional refresh token. If the application manages it in a cookie, omit the field and set `response_model_exclude_none=True`. RefreshTokenRequest models a JSON body for clients using that transport. Response tokens and the one-time APIKeyCreatedResponse.api_key are serialized as plaintext for delivery. Keep these responses out of logs.

SecretStr masks parsed request values. Validation errors can still include the original input. See `examples/schemas/validation_errors.py` for an optional application-wide handler that returns a generic 422 response. Installing it changes the default error shape. Document that response on affected routes.

### Account and profile changes

Use RegisterRequest for password enrollment and UserCreateRequest for provisioning without a password. UserResponse includes private account details. Return UserProfileResponse for public profiles. Keep email changes in a separate verification flow.

```python
from albus.backend.schemas.users import UserUpdateRequest

patch = UserUpdateRequest(full_name=None)
assert patch.changes() == {"full_name": None}
```

An omitted field is preserved. An explicit null clears only a field listed in the schema's clearable set. Empty updates, unknown fields and attempts to set account privileges are rejected. The service must authorize the operation before applying changes. Check requested scopes, agents and model profiles against the current user's permissions.

Validate ORM instances after flushing generated IDs and timestamps, with all required scalar fields loaded. Response models avoid lazy relationships and credential columns. Preferences expose named settings only. Raw JSON settings stay internal.

### Agent catalog

Use the existing builtin_cards query in the repository. Pass the requested kind to the query, count matching rows before pagination, and apply the requested offset and limit. For a public endpoint, retain the query's active, visible and built-in filters.

```python
from albus.backend.schemas.agents import CatalogFilterRequest, CatalogResponse


def catalog_page(rows, total: int, filters: CatalogFilterRequest) -> CatalogResponse:
    return CatalogResponse.model_validate(
        {
            "items": list(rows),
            "total": total,
            "offset": filters.offset,
            "limit": filters.limit,
        }
    )
```

Supply rows from `result.mappings()`. Each card includes kind, id, name, display_name, description, icon_key, category, status and sort_order. Use CatalogCardResponse individually if the frontend expects an unwrapped list. Registry creation and updates omit is_builtin because deployment owns that flag.

## Tests

The contract tests run without a database. For ORM tests, install the typed users and agents packages and set ALBUS_TEST_DATABASE_URL to an asyncpg URL for a disposable PostgreSQL database with CREATE SCHEMA privileges. The integration test uses a randomly named schema and rolls back its transaction. It supports the original models.agents.cards query and the proposed queries.agents.catalog location.

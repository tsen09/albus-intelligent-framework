# Albus Backend

**Distribution** `albus-backend` · **Import** `albus.backend` · **Python** 3.13+ · **Status** Alpha

Albus Backend is the reusable application layer of the Albus Intelligent Application Framework. Its first goal is to let an application persist users, conversations and messages, then expose selected operations through FastAPI.

The package starts with a namespace and build configuration. The models, services and routers below describe the planned v1 API.

## Add the package to the Albus workspace

Place this directory at `backend/packages/albus-backend/`. From the repository's `backend/` directory, create the package initializer if it does not already exist.

```bash
mkdir -p packages/albus-backend/src/albus/backend
touch packages/albus-backend/src/albus/backend/__init__.py
```

Leave `src/albus/` without an `__init__.py` in each distribution so the packages can share the native Python namespace.

In the workspace root's `pyproject.toml`, add `"packages/albus-backend"` to `[tool.uv.workspace].members` if an existing pattern such as `"packages/*"` does not cover it. Ensure `albus-shared` is also a member. Merge these entries into the existing tables, preserving the other dependencies and sources.

```toml
[project]
dependencies = [
    # Keep existing dependencies.
    "albus-backend",
]

[tool.uv.sources]
# Keep existing sources.
albus-backend = { workspace = true }
```

Run the following from `backend/` to update the workspace lockfile, check the import and build a wheel.

```bash
uv sync
uv run python -c "import albus.backend as backend; print(backend.__file__)"
uv build --package albus-backend --wheel
```

The package resolves `albus-shared` from the local workspace. For installation outside this repository, make both distributions available to the consuming project.

## Planned v1 API

| Module under `albus.backend` | Responsibility |
| --- | --- |
| `database` | Define the SQLAlchemy base and create async engines and sessions from application settings. |
| `database.models` | Map users, conversations and messages to PostgreSQL tables. |
| `schemas` | Validate request data and select fields for responses with Pydantic. |
| `repositories` | Execute queries against an injected async session. |
| `services` | Apply business rules and coordinate repository operations. |
| `api.v1.routers` | Expose operations through routers that applications can register individually. |

## Reusing the user model

The intended public import for an application using the standard `users` table is:

```python
from albus.backend.database.models import User
```

Choose the extension strategy based on which application owns user identity.

- **Standard identity** — Use `User` directly when its fields are sufficient.
- **Additional application fields** — Keep `User` and add a profile table with a unique foreign key to `users.id`. For example, Zelda can store an employee ID and department while conversations continue to reference the same user.
- **Independent identity** — Use `UserMixin` with an application-owned declarative base. Supply the corresponding repositories and relationships explicitly. A mixin alone does not redirect existing foreign keys or services.

## Application responsibilities

The host application creates the FastAPI instance, loads configuration, manages engine lifetime, supplies dependencies and registers routers. It owns Alembic migrations and should include all relevant model metadata when generating revisions.

Keep package imports free of database connections and credential checks. An application should be able to import a model without starting a server or initializing an agent.

`albus-shared` supplies common infrastructure. Applications that use AI agents can connect `albus-harness` through their own services. The backend package has no required harness dependency.

## License

MIT. See the Albus repository's root LICENSE file.

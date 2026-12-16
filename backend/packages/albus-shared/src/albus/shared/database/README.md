# Albus database access

`albus.shared.database` manages asynchronous access to Albus’s internal PostgreSQL database. The module lives alongside `albus.shared.config` in the editable `albus-shared` package.

Use SQLAlchemy 2.x with asyncio, asyncpg, and structlog. Configure one async engine and connection pool per worker, with one event loop per worker. SQLAlchemy opens the first physical connection when the application checks out a connection. Allocate a separate session for each concurrent task.

## Configuration

Set the connection details in the active environment’s TOML file. For example, use the following in `backend/config/development.toml`.

```toml
[database]
driver = "postgresql+asyncpg"
host = "localhost"
port = 5432
name = "albus_dev"
```

Keep credentials outside TOML. The examples assume the Albus settings loader maps the following environment variables to `database.username` and `database.password`. For local development, set them in the repository root’s untracked `.env` file. Replace the password placeholder with the provisioned secret.

```dotenv
ENV=development
ALBUS_DATABASE__USERNAME=albus_app
ALBUS_DATABASE__PASSWORD=replace_with_local_secret
```

From `backend/`, verify that the settings loader accepts the configuration without printing the credentials.

```bash
uv run --env-file ../.env python - <<'PY'
from albus.shared.config import get_settings

get_settings()
print("Albus settings validated.")
PY
```

If validation reports missing credentials even though both variables are set, check how the loader maps environment variables into the nested database settings. Loading a file into the process environment and validating the resulting settings are separate steps. Settings validation alone does not establish a database connection.

## PostgreSQL access

Use a dedicated runtime role for application queries and a separate migration role for schema changes. The example assumes an existing `albus_dev` database and an `app` schema dedicated to Albus. Adjust the names and narrow the grants if the application uses only a subset of the tables.

Have an administrator create the login once and provision its password separately.

```sql
CREATE ROLE albus_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
GRANT CONNECT ON DATABASE albus_dev TO albus_app;
```

Connect to `albus_dev` and apply the following grants as the relevant object owner or an authorized administrator.

```sql
GRANT USAGE ON SCHEMA app TO albus_app;

GRANT SELECT, INSERT, UPDATE, DELETE
ON ALL TABLES IN SCHEMA app TO albus_app;

GRANT USAGE ON ALL SEQUENCES IN SCHEMA app TO albus_app;
```

These grants cover existing objects. If every new application table should receive the same grants, run the following in `albus_dev` as the role that will create those objects during migrations.

```sql
ALTER DEFAULT PRIVILEGES IN SCHEMA app
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO albus_app;

ALTER DEFAULT PRIVILEGES IN SCHEMA app
    GRANT USAGE ON SEQUENCES TO albus_app;
```

Default privileges apply to objects created by the role whose defaults were changed. Review effective access after migrations, including grants through role memberships and `PUBLIC`. Keep SQL echo disabled for sensitive workloads because SQL text can include literal values.

## Application lifecycle

The examples assume the database module retains the lifecycle helper names `check_databases()` and `dispose_engines()`. Both operate on the single Albus engine.

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from albus.shared.database import check_databases, dispose_engines


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await check_databases()
        yield
    finally:
        await dispose_engines()


app = FastAPI(lifespan=lifespan)
```

If the application already defines a lifespan, merge these calls into it. Check connectivity before accepting requests and dispose of the pool after outstanding work finishes. Verify table and sequence privileges separately. Restart workers after changing connection settings.

## Sessions and transactions

The examples assume `get_db_session()` commits on successful exit, rolls back on exceptions, and closes the session in either case. Keep related operations in the same session when they must succeed or fail together.

The following example records an agent event in an illustrative `app.agent_events` table. Create the table through a migration before using the example.

```python
from sqlalchemy import text

from albus.shared.database import get_db_session


async def record_agent_event(run_id: str, event_type: str) -> None:
    async with get_db_session() as session:
        await session.execute(
            text(
                "INSERT INTO app.agent_events (run_id, event_type) "
                "VALUES (:run_id, :event_type)"
            ),
            {"run_id": run_id, "event_type": event_type},
        )
```

Bind values as parameters. For concurrent work, open a separate session inside each task. Avoid holding a transaction open while waiting for an LLM response or an external tool call.

## FastAPI dependencies

Use `get_db` to provide a request-scoped session. The example assumes the dependency closes the session and leaves transaction boundaries to the caller.

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from albus.shared.database import get_db

router = APIRouter()
DatabaseSession = Annotated[AsyncSession, Depends(get_db)]


@router.get("/health/database")
async def database_health(db: DatabaseSession) -> dict[str, bool]:
    async with db.begin():
        result = await db.scalar(text("SELECT 1"))
    return {"connected": result == 1}
```

For writes, enter `async with db.begin()` before the first database operation and let the block finish before returning success. If a service already owns the transaction, pass its session to the repository and let the service handle the commit or rollback.

## Lower-level API

| Export | Use |
| --- | --- |
| `Base` | Declare ORM models managed by Albus migrations. |
| `get_engine()` | Access the async engine for SQLAlchemy Core operations. |
| `get_session_factory()` | Obtain the async session factory for custom session lifecycles. |
| `get_db_session()` | Group work in a managed transaction. |
| `get_db` | Inject a session into a FastAPI route. |
| `check_databases()` | Probe database connectivity during startup. |
| `dispose_engines()` | Release the connection pool during shutdown. |

For standalone scripts and background workers, call `await dispose_engines()` in a `finally` block when the process finishes using the engine. Keep the pool available across requests in a long-running worker.

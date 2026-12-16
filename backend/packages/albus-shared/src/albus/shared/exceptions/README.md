# Albus shared exceptions

`albus.shared.exceptions` provides a common error vocabulary for the backend, shared infrastructure and agent harness. Every domain inherits from `AlbusError`, which extends Python’s `Exception`. MCP failures also inherit from `ToolError`. The module uses only the standard library.

## Domains

| Module | Catch a domain | Example |
|---|---|---|
| [configuration](configuration.py) | `ConfigurationError` | `MissingSettingError` |
| [authentication](authentication.py) | `AuthenticationError` | `InvalidCredentialsError` |
| [authorization](authorization.py) | `AuthorizationError` | `UserNotAuthorizedError` |
| [application](application.py) | `ApplicationError` | `RequestValidationError` |
| [database](database.py) | `DatabaseError` | `DatabaseConnectionError` |
| [llm](llm.py) | `LLMError` | `LLMTimeoutError` |
| [agents](agents.py) | `AgentError` | `AgentNotFoundError` |
| [tools](tools.py) | `ToolError` | `ToolNotFoundError` |
| [mcp](mcp.py) | `MCPError` | `MCPConnectionError` |
| [workflows](workflows.py) | `WorkflowError` | `WorkflowStateError` |
| [retrieval](retrieval.py) | `RetrievalError` | `EmbeddingGenerationError` |
| [ingestion](ingestion.py) | `IngestionError` | `UnsupportedDocumentError` |
| [memory](memory.py) | `MemoryStoreError` | `MemoryReadError` |
| [cache](cache.py) | `CacheError` | `CacheConnectionError` |
| [integrations](integrations.py) | `IntegrationError` | `ExternalServiceTimeoutError` |
| [guardrails](guardrails.py) | `GuardrailError` | `InputPolicyViolationError` |

## Installation

Extract the archive into `backend/packages/albus-shared/`. It adds `src/albus/shared/exceptions/` and a unit test file. The existing shared package initializer and build files stay intact. No new runtime dependencies are required.

From `backend/`, run the tests against the installed package.

```bash
uv run python -m unittest discover -s packages/albus-shared/tests/unit/exceptions -v
```

Code in another distribution that directly imports these classes should declare `albus-shared` as a dependency and use the backend's local source mapping during development. For a harness that must run independently, translate its native exceptions in the backend adapter instead.

## Raise at the operation boundary

```python
from albus.shared.exceptions import UserNotAuthorizedError


def require_report_access(*, allowed: bool) -> None:
    if not allowed:
        raise UserNotAuthorizedError(context={"operation": "report.read"})
```

Translate known provider failures once. Preserve the cause for debugging. For SDK-specific timeouts, catch the appropriate SDK exception as well.

```python
import asyncio

from albus.shared.exceptions import LLMTimeoutError


async def invoke_model(model, messages, timeout_seconds: float):
    try:
        async with asyncio.timeout(timeout_seconds):
            return await model.ainvoke(messages)
    except TimeoutError as exc:
        raise LLMTimeoutError(context={"timeout_seconds": timeout_seconds}) from exc
```

Do not intercept cancellation. Catch the narrowest actionable type first. For example, handle `LLMTimeoutError` before `LLMError`, then use `AlbusError` at the outer application boundary.

## Public and diagnostic data

| Attribute | Intended use |
|---|---|
| `code` | Stable machine-readable identifier, such as `llm.timeout`. Keep existing values stable when renaming classes. |
| `public_message` | Fixed class-level message. Review before exposing a domain or resource name. |
| `str(error)` | Optional diagnostic message supplied when raising. Defaults to the public message. |
| `context` | Shallow copy of the supplied dictionary. Keep it small and avoid credentials, prompts and database records. |
| `retryable` | Hint that the cause may be temporary. Defaults to false. |
| `to_public_dict()` | Returns only `code` and `message`. Excludes the original message, context and cause. |

Tracebacks and chained exceptions can contain private data. Apply redaction to diagnostic logs. Never serialize `vars(error)` into an API response. Retry only when the operation is safe to repeat, a retry budget remains and the request deadline permits it. A timed-out write may already have succeeded.

## FastAPI integration

Register handlers in the application layer. Choose statuses by operation. A provider credential failure is an upstream issue and should not trigger a user login prompt. This example handles only authorization and upstream model timeouts.

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from albus.shared.exceptions import AuthorizationError, LLMTimeoutError


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(AuthorizationError)
    async def forbidden(request: Request, exc: AuthorizationError) -> JSONResponse:
        return JSONResponse(status_code=403, content=exc.to_public_dict())

    @app.exception_handler(LLMTimeoutError)
    async def upstream_timeout(request: Request, exc: LLMTimeoutError) -> JSONResponse:
        return JSONResponse(status_code=504, content=exc.to_public_dict())
```

Call `register_handlers(app)` during application setup. For a stream that has already sent its HTTP headers, use the application's stream error event format and close the stream. Import the application validation error under an alias if also using FastAPI's `RequestValidationError`.

## Migrating existing configuration errors

The existing `albus.shared.config.loader.ConfigurationError` and the new class are separate types until you integrate them. Check the existing constructor and any custom attributes first. If it accepts a single message and has no additional behavior, replace the local class definition in `config/loader.py` with this explicit re-export.

```python
from albus.shared.exceptions import ConfigurationError as ConfigurationError
```

This preserves the old import path. If the existing class has custom behavior, inherit from the new class under an alias and retain the behavior. Raise the same local subclass consistently during migration. Repeat this review for any existing database or logging exceptions.

## Adding a new type

Choose the closest domain parent, assign a unique dotted code and a public message, then export the class in `exceptions/__init__.py` and its `__all__`. Add a dedicated type when a caller needs a distinct handling decision. Use context for details such as the operation name or timeout duration.

# Albus configuration

`albus.shared.config` gives the backend a validated `Settings` object for the selected environment. Use `get_settings()` at the application boundary, then pass the relevant section to the component that needs it. For example, the server reads `settings.application` and the connection pool uses `settings.database`.

Albus uses one internal PostgreSQL database per environment.

**Where to make changes**

| I want to… | Where to start |
|---|---|
| Run Albus locally | [Quick start](#quick-start) |
| Change the server port for one deployment | [Environment files](#environment-files) |
| Understand which value wins | [Precedence and merging](#precedence-and-merging) |
| Configure a conversation agent | [Configure agents and models](#configure-agents-and-models) |
| Read validated settings in a service | [Python API](#python-api) |
| Check which fields my checkout supports | [Settings reference](#settings-reference) |
| Diagnose missing database credentials | [Troubleshooting](#troubleshooting) |

## Quick start

Run these commands from the repository root. The setup script prepares Python 3.13 and installs the backend, `albus-shared`, and `albus-harness` into `backend/.venv`.

```bash
bash albus.sh setup
```

Edit the root `.env` file, preserving any existing settings. Replace the placeholder with the password provisioned for your local application role. Keep this file out of version control.

```dotenv
ENV=development
ALBUS_DATABASE__USERNAME=albus_app
ALBUS_DATABASE__PASSWORD="replace-with-local-database-password"
```

These examples use the `ALBUS_` prefix and two underscores between nested fields. The Python loader must map these names to `database.username` and `database.password`. If either field is missing during validation, follow the [credential checks](#missing-database-credentials) before changing the database role.

Review the existing sections in `backend/config/development.toml`. The following example shows local values. Edit any existing tables in place to avoid duplicate TOML headers.

```toml
[application]
name = "Albus"
host = "127.0.0.1"
port = 8000
debug = true
reload = true

[database]
driver = "postgresql+asyncpg"
host = "localhost"
port = 5432
name = "albus_dev"

[logging]
level = "INFO"
console_enabled = true
file_enabled = true
directory = "logs"
```

### Check the configuration before starting the server

Run the settings check in a subshell so your terminal stays at the repository root.

```bash
(
    cd backend || exit 1
    uv run --env-file ../.env python - <<'PY'
from albus.shared.config import get_settings

settings = get_settings()
print("Application", settings.application.host, settings.application.port)
print("Database", settings.database.host, settings.database.port, settings.database.name)
PY
)
```

Check the resolved host, port, and database name before starting the server. Successful settings validation leaves database connectivity and permissions to be checked separately. See [Albus database access](../database/README.md) for role provisioning and connection checks.

```bash
bash albus.sh run
```

## Environment files

Set `ENV` explicitly.

Use the same section names across environments. For example, to change the development port, edit `port` inside the existing `[application]` table in `development.toml`. Leave the production file unchanged.

## Configuration loading lifecycle

The [launcher](../../../../../../../scripts/run.sh) and a direct Python call enter the configuration process at different points. The launcher prepares the process environment and checks the selected file. The settings package builds and validates the Python object.

```mermaid
flowchart TD
    A["albus.sh run"] --> B["Resolve paths and load dotenv"]
    B --> C["Check ENV and selected TOML file"]
    C --> D["get_settings()"]
    E["Python test with uv --env-file"] --> D
    D --> F["load_settings() on first load"]
    F --> G{"Settings valid?"}
    G -->|Yes| H["Return Settings"]
    G -->|No| I["Raise ConfigurationError"]
    H --> J["Read application, database and logging sections"]
```

The diagram follows the installed configuration package. If the package or its `get_settings` entry point is absent, the launcher has a separate fallback that reads only server options. A validation error from `get_settings()` stops startup.

### Precedence and merging

The launcher resolves values in two stages.

| Stage | Behavior |
|---|---|
| Process environment | An exported value wins over the same key in the dotenv file, even when the exported value is empty. |
| Environment selection | The resulting `ENV` selects exactly one environment file. |
| Python settings | [loader.py](loader.py) and [settings.py](settings.py) determine how TOML values, environment variables and any explicit overrides are combined. |
| Server fallback | For each server option, the fallback uses an environment override first, then the selected TOML file, then `base.toml` if present. |

For example, if the shell sets `ENV=testing` and the root `.env` sets `ENV=development`, the launcher selects `testing.toml`. Other values from the root file can still apply. Confirm the resolved database before running tests that write data.

To check whether the Python loader accepts a port override, run this from the repository root. A successful check prints `9000`.

```bash
(
    cd backend || exit 1
    ALBUS_APPLICATION__PORT=9000 uv run --env-file ../.env python - <<'PY'
from albus.shared.config import get_settings

print(get_settings().application.port)
PY
)
```

### File discovery and the launcher

| Variable | Default | Purpose |
| --- | --- | --- |
| `ENV` | Required | Select the environment. |
| `ALBUS_CONFIG_DIR` | `backend/config` | Locate the TOML files. |
| `ALBUS_ENV_FILE` | Repository root `.env` | Select the dotenv file. A custom file must exist. |
| `ALBUS_APP_MODULE` | `app.main:app` if `backend/app/main.py` exists, otherwise `src.main:app` | Select the Uvicorn import target. |

Set custom paths in the shell before launch. Relative paths resolve from the caller’s working directory. The launcher selects these paths before reading dotenv values.

```bash
ENV=testing bash albus.sh run
ALBUS_CONFIG_DIR=backend/config ALBUS_ENV_FILE=.env.local bash albus.sh run
```

Selecting `testing` still allows existing environment variables to affect the database target. Use separate test credentials and check the resolved database name.

The launcher disables dotenv interpolation. Use literal values in the file. For direct tests, supply the dotenv path explicitly to `uv` so the test process receives the variables.

## Configure agents and models

**Optional harness integration.** The following example defines a profile convention for `ConversationAgent`. Use it if your installed settings model declares `llm` and `agents` and your harness supports profile selection. The [settings reference](#settings-reference) includes a command to inspect the available fields.

A provider identifies the adapter and the environment variable holding its credential. A profile pairs that provider with a model and output limit. An agent selects a profile by name.

Define shared profiles in `base.toml`.

```toml
[llm.providers.openrouter]
api_key_env = "OPENROUTER_API_KEY"
base_url = "https://openrouter.ai/api/v1"

[llm.providers.openai]
api_key_env = "OPENAI_API_KEY"

[llm.profiles.router_mini]
provider = "openrouter"
model = "openai/gpt-5-mini"
max_output_tokens = 4096

[llm.profiles.openai_mini]
provider = "openai"
model = "gpt-5-mini"
max_output_tokens = 4096
```

Select a profile for `ConversationAgent` in `development.toml`.

```toml
[agents.conversation_agent]
enabled = true
model_profile = "router_mini"
streaming_enabled = true
max_tool_calls = 4
execution_timeout_seconds = 60
```

For isolated tests, use a local fixture in `testing.toml`. The harness must implement the mock adapter.

```toml
[llm]
allow_remote = false

[llm.providers.mock]

[llm.profiles.fixture]
provider = "mock"
model = "fixture"
max_output_tokens = 512

[agents.conversation_agent]
enabled = true
model_profile = "fixture"
streaming_enabled = false
max_tool_calls = 0
execution_timeout_seconds = 10
```

### Switch one agent

To move the conversation agent from OpenRouter to OpenAI, provide `OPENAI_API_KEY` and change only the existing `model_profile` field in the development agent table.

```toml
[agents.conversation_agent]
model_profile = "openai_mini"
```

Keep the other fields in that table. If the loader supports nested overrides, you can switch profiles for a single run.

```bash
ALBUS_AGENTS__CONVERSATION_AGENT__MODEL_PROFILE=openai_mini bash albus.sh run
```

### Add a profile without changing other agents

For shorter answers, define a separate profile and select it only for the agents that need it.

```toml
[llm.profiles.conversation_short]
provider = "openai"
model = "gpt-5-mini"
max_output_tokens = 1024
```

### Register a provider or agent

Add a provider table with the credential variable name, define a profile that references it, and assign that profile to an agent. Register the corresponding adapter and agent implementation in `albus-harness`. Keep secret values outside TOML. The runtime must enforce tool budgets and provide local substitutes for isolated tests.

## Python API

Use public imports for application code. Pass an existing settings instance to helpers so tests can supply their own configuration.

```python
from albus.shared.config import Settings, get_settings


def describe_server(settings: Settings) -> str:
    app = settings.application
    return f"{app.name} on {app.host}:{app.port}"


settings = get_settings()
print(describe_server(settings))
```

Treat the returned settings as read-only. Restart workers after editing configuration or rotating credentials so process-local state and connection pools are rebuilt. Avoid logging entire settings objects, environment mappings, or database URLs containing credentials.

### Resolve an agent for the harness

For the optional profile layout above, resolve the references at startup and pass the selected model to the agent factory. This example assumes the sections expose mappings. It prints only the agent name, provider and model identifier.

```python
from albus.shared.config import get_settings

settings = get_settings()
name = "conversation_agent"
agent = settings.agents[name]
if agent.enabled:
    profile = settings.llm.profiles[agent.model_profile]
    print(name, profile.provider, profile.model)
```

### Independent snapshots and tests

Use a fresh Python process to test changes without relying on cache internals. From the repository root, run the existing settings test with a dedicated, untracked `.env.testing` file.

```bash
(
    cd backend || exit 1
    ENV=testing uv run --env-file ../.env.testing python tests/quick_tests/test_settings.py
)
```

A fresh process still inherits exported variables. Check the database target before running integration tests. To inspect the exact arguments supported by the installed loader, run the following from `backend/`.

```bash
uv run python - <<'PY'
from inspect import signature
from albus.shared.config.settings import load_settings

print(signature(load_settings))
PY
```

### Cache and updates

Restart workers after changing TOML files or rotating credentials. Existing settings references and database pools retain their original values. If `get_settings` exposes `cache_clear()`, clear it before and after tests that patch the environment. Otherwise, use the separate-process approach above.

## Settings reference

| Section | Common fields | Use |
|---|---|---|
| `application` | `name`, `host`, `port`, `debug`, `reload` | Configure the backend. The launcher accepts ports from 1 through 65535. |
| `database` | `driver`, `host`, `port`, `name`, `username`, `password` | Connect to the internal PostgreSQL database. Supply credentials separately. |
| `logging` | `level`, `console_enabled`, `file_enabled`, `directory` | Select log verbosity and destinations. |
| `llm` and `agents` | Optional profile example above | Select providers, models and agent limits when supported. |

Inspect the Pydantic model directly to see which sections and fields your installed version declares. This prints names only and does not call `get_settings()`, so it also works when required credentials are missing.

```bash
(
    cd backend || exit 1
    uv run python - <<'PY'
from albus.shared.config import Settings

for name, field in Settings.model_fields.items():
    nested = getattr(field.annotation, "model_fields", {})
    print(name, ", ".join(nested) or "see field annotation")
PY
)
```

## Troubleshooting

### Missing database credentials

If validation reports `database.username — Field required` or `database.password — Field required`, first check the Python process that runs the test. This command prints presence only.

```bash
(
    cd backend || exit 1
    uv run --env-file ../.env python - <<'PY'
import os

for name in ("ENV", "ALBUS_DATABASE__USERNAME", "ALBUS_DATABASE__PASSWORD"):
    value = os.getenv(name)
    state = "MISSING" if value is None else "EMPTY" if not value.strip() else "SET"
    print(name, state)
PY
)
```

- **MISSING** — Check the file path and spelling of the variable.
- **EMPTY** — Check for a blank assignment in the shell or dotenv file.
- **SET** — If validation still fails, inspect the loader’s prefix, nested delimiter, field aliases, and merge order. Verify that both keys reach the nested database mapping before validation.

From the repository root, locate the relevant code with the following command.

```bash
grep -rnE --include='*.py' \
    'env_prefix|env_nested_delimiter|ALBUS_|os\.environ|os\.getenv|model_validate|BaseSettings' \
    backend/packages/albus-shared/src/albus/shared/config
```

If the loader passes a TOML dictionary directly to a Pydantic `BaseModel`, it must explicitly merge the environment values or use a settings source that reads them. Check the names of the resulting fields without printing their values.

### Other startup failures

| Symptom | Check |
| --- | --- |
| Invalid environment | Use `testing` instead of `test` and check the current shell’s `ENV`. |
| Missing TOML file | Inspect `ALBUS_CONFIG_DIR`, the selected file, and any shared file required by the Python loader. |
| Extra inputs rejected | Compare the TOML field names with the installed schemas. Remove unsupported sections. |
| Settings validate but PostgreSQL rejects the connection | Verify the target database, role, credentials, network access, and grants. |
| Changes appear ignored | Check shell overrides, the selected dotenv file, and running worker processes. |
| Import fails | Run `bash albus.sh setup` and verify that `albus-shared` resolves from the expected checkout. |

For implementation details, see [public exports](__init__.py), [environment definitions](enums.py), [source loading](loader.py), and [settings validation](settings.py).

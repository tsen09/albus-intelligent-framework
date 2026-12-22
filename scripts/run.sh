#!/usr/bin/env bash

set -Eeuo pipefail

# ============================================================================
# Albus - Modular Python Backend Framework
# Application Startup Script
# ============================================================================

# ----------------------------------------------------------------------------
# Project Paths
# ----------------------------------------------------------------------------

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

SCRIPTS_DIR="$PROJECT_ROOT/scripts"
export ALBUS_CONFIG_DIR="${ALBUS_CONFIG_DIR:-$PROJECT_ROOT/backend/config}"

export ALBUS_ENV_FILE="${ALBUS_ENV_FILE:-$PROJECT_ROOT/.env}"
SETUP_SCRIPT="$SCRIPTS_DIR/setup.sh"

VENV_DIR="$PROJECT_ROOT/backend/.venv"
VENV_PYTHON="$VENV_DIR/bin/python"

# ----------------------------------------------------------------------------
# Shared Terminal Utilities
# ----------------------------------------------------------------------------

source "$SCRIPTS_DIR/lib/common.sh"

# ============================================================================
# Environment Validation & Setup
# ============================================================================

is_setup_complete() {
    [[ -x "$VENV_PYTHON" ]] || return 1
    "$VENV_PYTHON" - >/dev/null 2>&1 <<'PYTHON'
import sys
from importlib.metadata import version
from importlib.util import find_spec

for name in ("albus-shared", "albus-harness"):
    version(name)
if sys.version_info < (3, 13) or not all(find_spec(m) for m in ("dotenv", "uvicorn")):
    sys.exit(1)
PYTHON
}

confirm_setup() {

    printf '\n'
    printf '%bSETUP REQUIRED%b\n' "${AMBER:-}" "${RESET:-}"
    printf '  Albus has not been set up yet.\n'
    printf '  You need to configure the project environment before launching it.\n\n'

    if [[ ! -t 0 ]]; then
        log_error "Setup required. Run './albus.sh setup' first."
        exit 1
    fi

    read -r -p "  Would you like to set up Albus now? [y/N]: " response

    case "$response" in
        [yY]|[yY][eE][sS])
            printf '\n'
            log_info "Starting Albus setup..."
            ;;

        *)
            printf '\n'
            log_info "Startup cancelled. Run './albus.sh setup' when ready."
            exit 0
            ;;
    esac
}

ensure_setup() {

    if is_setup_complete; then
        log_success "Project environment is ready."
        return 0
    fi

    confirm_setup

    if [[ ! -f "$SETUP_SCRIPT" ]]; then
        log_error "Setup script not found: $SETUP_SCRIPT"
        exit 1
    fi

    bash "$SETUP_SCRIPT"

    printf '\n'

    if ! is_setup_complete; then
        log_error "Albus setup did not complete successfully."
        log_error "Please check the setup logs and try again."
        exit 1
    fi

    log_success "Project environment is ready."
}

# ============================================================================
# Application startup
# ============================================================================

print_banner
ensure_setup

# Resolve explicit relative paths from the caller's directory before changing it.
[[ "$ALBUS_CONFIG_DIR" == /* ]] || export ALBUS_CONFIG_DIR="$PWD/$ALBUS_CONFIG_DIR"
[[ "$ALBUS_ENV_FILE" == /* ]] || export ALBUS_ENV_FILE="$PWD/$ALBUS_ENV_FILE"
cd "$PROJECT_ROOT/backend"

# Keep a supervisor only when the browser services are enabled.
exec "$VENV_PYTHON" - <<'PY'
import os
import shutil
import signal
import subprocess
import sys
import time
import tomllib
from importlib import import_module
from pathlib import Path

from dotenv import load_dotenv

root = Path.cwd().parent
env = os.environ
# Resolve Node before loading backend-only environment variables.
node = shutil.which("node")
ui_env = {key: env[key] for key in (
    "PATH", "HOME", "USER", "LANG", "TERM", "TMPDIR", "XDG_CACHE_HOME",
    "LC_ALL", "NO_COLOR", "FORCE_COLOR"
) if key in env}

dotenv = Path(env["ALBUS_ENV_FILE"])
if dotenv.is_file():
    load_dotenv(dotenv, override=False, interpolate=False)
elif dotenv != root / ".env":
    sys.exit(f"Missing ALBUS_ENV_FILE at {dotenv}")

stage = env.get("ENV")
if stage not in {"development", "testing", "staging", "production"}:
    sys.exit("Set ENV to development, testing, staging or production.")

directory = Path(env["ALBUS_CONFIG_DIR"])
# Preserve direct config layouts and support backend/config/global/.
if not (directory / f"{stage}.toml").is_file() and (directory / "global").is_dir():
    directory /= "global"

sections = {"application": {}, "frontend": {}}
for path in (directory / "base.toml", directory / f"{stage}.toml"):
    if path.name == "base.toml" and not path.exists():
        continue
    try:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
    except (OSError, ValueError) as exc:
        sys.exit(f"Cannot load {path}: {exc}")
    for name, values in sections.items():
        section = data.get(name, {})
        if not isinstance(section, dict):
            sys.exit(f"Expected [{name}] in {path}")
        values.update(section)

try:
    config = import_module("albus.shared.config")
except ModuleNotFoundError as exc:
    if exc.name not in {"albus", "albus.shared", "albus.shared.config"}:
        raise
    config = None

settings = config.get_settings() if hasattr(config, "get_settings") else None


def option(section, key, default=None):
    model = getattr(settings, section, None)
    value = getattr(model, key, sections[section].get(key, default))
    return env.get(f"ALBUS_{section.upper()}__{key.upper()}", value)


def flag(section, key, default):
    value = option(section, key, default)
    if type(value) is bool:
        return value
    if isinstance(value, str):
        parsed = {"true": True, "false": False, "1": True, "0": False}.get(
            value.strip().lower()
        )
        if parsed is not None:
            return parsed
    sys.exit(f"Invalid {section}.{key} (expected true or false)")


def address(section, default_host=None, default_port=None):
    host = option(section, "host", default_host)
    port = option(section, "port", default_port)
    if not isinstance(host, str) or not host.strip() or host.strip().startswith("-"):
        sys.exit(f"Invalid {section}.host")
    if isinstance(port, str) and port.isdecimal():
        port = int(port)
    if type(port) is not int or not 1 <= port <= 65535:
        sys.exit(f"Invalid {section}.port (expected 1–65535)")
    return host.strip(), port


def url(host, port):
    host = {"0.0.0.0": "127.0.0.1", "::": "::1"}.get(host, host)
    if ":" in host:
        host = f"[{host}]"
    return f"http://{host}:{port}"


host, port = address("application")
reload = flag("application", "reload", False)
module = env.get("ALBUS_APP_MODULE") or (
    "app.main:app" if Path("app/main.py").is_file() else "src.main:app"
)
args = [sys.executable, "-m", "uvicorn", module, "--host", host, "--port", str(port)]
if reload:
    args.append("--reload")

print(f"Albus | {stage} | {module} | {url(host, port)} | reload={reload}", flush=True)
if not flag("frontend", "enabled", stage == "development"):
    os.execv(sys.executable, args)

ui_host, ui_port = address("frontend", "127.0.0.1", 3000)
if ui_port == port:
    sys.exit("Choose different application.port and frontend.port values.")

frontend = root / "frontend"
vite = frontend / "node_modules/vite/bin/vite.js"
if not node:
    sys.exit("Node.js is required for the frontend. Check your WSL PATH.")
if not (frontend / "package.json").is_file():
    sys.exit(f"Missing {frontend / 'package.json'}")
if not vite.is_file():
    sys.exit("Vite is missing. Run 'npm --prefix frontend install' from the project root.")

# Single-underscore launcher variables stay outside the backend settings schema.
docs = root / "docs"
next_cli = docs / "node_modules/next/dist/bin/next"
docs_port_raw = env.get("ALBUS_DOCS_PORT", "3001")
if not docs_port_raw.isdecimal() or not 1 <= int(docs_port_raw) <= 65535:
    sys.exit("ALBUS_DOCS_PORT must be an integer between 1 and 65535.")
docs_port = int(docs_port_raw)
if docs_port in {port, ui_port}:
    sys.exit("ALBUS_DOCS_PORT must differ from the frontend and backend ports.")
docs_mode = env.get("ALBUS_DOCS_MODE", "start").strip().lower()
if docs_mode not in {"start", "dev"}:
    sys.exit("ALBUS_DOCS_MODE must be start or dev.")
if not next_cli.is_file() or not (docs / "package.json").is_file():
    sys.exit("Fumadocs is missing. Restore docs/ and run ./albus.sh setup.")
if docs_mode == "start" and not (docs / ".next/BUILD_ID").is_file():
    sys.exit("Missing documentation build. Run npm --prefix docs run build.")
docs_env = dict(ui_env, NEXT_TELEMETRY_DISABLED="1", ALBUS_APP_URL="")
docs_args = [node, str(next_cli), docs_mode, "-H", "127.0.0.1", "-p", str(docs_port)]
if docs_mode == "dev":
    docs_args.append("--webpack")
    docs_env["ALBUS_API_DOCS_URL"] = url(host, port) + "/docs"

ui_env.update(
    ALBUS_DOCS_URL=url("127.0.0.1", docs_port),
    ALBUS_FRONTEND_HOST=ui_host,
    ALBUS_FRONTEND_PORT=str(ui_port),
    ALBUS_BACKEND_URL=url(host, port),
)
# Launch local Vite directly so package manager wrappers cannot orphan it.
ui_args = [node, str(vite), "--host", ui_host, "--port", str(ui_port), "--strictPort"]
print(f"Frontend | {url(ui_host, ui_port)} | Ctrl+C stops all services", flush=True)
print(f"Documentation | {url(ui_host, ui_port)}/docs | Next.js {docs_mode} on {docs_port}", flush=True)

children = {}
stop_signal = None


def request_stop(signum, frame):
    global stop_signal
    stop_signal = signum


def signal_groups(sig):
    for child in children.values():
        try:
            os.killpg(child.pid, sig)
        except ProcessLookupError:
            pass


for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
    signal.signal(sig, request_stop)

status = 0
try:
    children["Backend"] = subprocess.Popen(
        args, stdin=subprocess.DEVNULL, start_new_session=True
    )
    children["Documentation"] = subprocess.Popen(
        docs_args, cwd=docs, env=docs_env,
        stdin=subprocess.DEVNULL, start_new_session=True,
    )
    children["Frontend"] = subprocess.Popen(
        ui_args, cwd=frontend, env=ui_env,
        stdin=subprocess.DEVNULL, start_new_session=True,
    )
    while stop_signal is None:
        for name, child in children.items():
            code = child.poll()
            if code is not None:
                print(f"{name} exited with status {code}.", file=sys.stderr)
                status = (128 - code if code < 0 else code) or 1
                break
        else:
            time.sleep(0.2)
            continue
        break
except OSError as exc:
    print(f"Cannot start Albus: {exc}", file=sys.stderr)
    status = 1
finally:
    print("Stopping Albus services...", flush=True)
    signal_groups(signal.SIGTERM)
    deadline = time.monotonic() + 8
    for child in children.values():
        try:
            child.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            break
    # Include any remaining reload workers, even if their parent exited.
    signal_groups(signal.SIGKILL)
    for child in children.values():
        child.wait()

sys.exit(status)
PY

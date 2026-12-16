#!/usr/bin/env bash
# Albus | Install the backend and local packages into one environment.
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
source "$SCRIPT_DIR/lib/common.sh"
if ! declare -F print_section >/dev/null; then
    print_section() { log_info "$1"; }
fi

cd "$PROJECT_ROOT/backend"
export UV_PROJECT_ENVIRONMENT="$PWD/.venv"
PYTHON="$UV_PROJECT_ENVIRONMENT/bin/python"
packages=(packages/albus-shared packages/albus-harness)

print_banner
print_section "1. Checking Albus project files"
for file in pyproject.toml packages/albus-shared/pyproject.toml packages/albus-harness/pyproject.toml; do
    if [[ ! -f "$file" ]]; then
        log_error "Missing backend/$file"
        exit 1
    fi
done

print_section "2. Preparing uv and Python 3.13"
if ! command -v uv >/dev/null; then
    if ! command -v curl >/dev/null; then
        log_error "Install curl or uv before running setup."
        exit 1
    fi
    log_info "Installing uv using the Astral installer..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi
uv --version
if ! uv python find 3.13 >/dev/null 2>&1; then
    uv python install 3.13
fi
interpreter="$(uv python find 3.13)"

print_section "3. Installing backend dependencies"
# uv includes the default dev group when declared. A workspace can also
# contain packages that are not direct dependencies of the backend.
sync_args=(--python "$interpreter")
if "$interpreter" - <<'PYTHON'
import tomllib

with open("pyproject.toml", "rb") as stream:
    tools = tomllib.load(stream).get("tool", {})
raise SystemExit("workspace" not in tools.get("uv", {}))
PYTHON
then
    sync_args+=(--all-packages)
fi
uv sync "${sync_args[@]}"

# Support standalone packages during migration to a uv workspace.
# Check installation paths to avoid accepting an unrelated PyPI distribution.
check_packages() {
    "$PYTHON" - "${packages[@]}" <<'PY'
import json
import sys
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

for path in map(Path, sys.argv[1:]):
    try:
        info = json.loads(distribution(path.name).read_text("direct_url.json") or "{}")
    except PackageNotFoundError:
        sys.exit(1)
    if info.get("url", "").rstrip("/") != path.resolve().as_uri() or not info.get("dir_info", {}).get("editable"):
        sys.exit(1)
PY
}

if ! check_packages; then
    log_info "Installing local Albus packages in editable mode..."
    uv pip install --python "$PYTHON" -e "${packages[0]}" -e "${packages[1]}"
fi

print_section "4. Verifying installation"
check_packages || { log_error "Local Albus packages are missing or not editable."; exit 1; }
uv pip check --python "$PYTHON"
"$PYTHON" -c 'import dotenv, uvicorn'
log_success "Albus installed in backend/.venv with $("$PYTHON" --version)"
log_info "Set ENV in the root .env or process environment, then run ./albus.sh run."
if declare -F print_footer >/dev/null; then print_footer; fi

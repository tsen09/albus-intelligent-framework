#!/usr/bin/env bash
# Albus | Install the backend, Vite reference client and Fumadocs.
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
packages=(packages/albus-shared packages/albus-harness packages/albus-backend)

print_banner
print_section "1. Checking Albus project files"
for file in pyproject.toml packages/albus-shared/pyproject.toml packages/albus-harness/pyproject.toml packages/albus-backend/pyproject.toml; do
    if [[ ! -f "$file" ]]; then
        log_error "Missing backend/$file"
        exit 1
    fi
done
# Install all three services by default, even before a root .env exists.
# An explicit shell override supports Python-only installations.
FRONTEND_DIR="$PROJECT_ROOT/frontend"
case "${ALBUS_FRONTEND__ENABLED:-true}" in
    true|True|TRUE|1) install_ui=true ;;
    false|False|FALSE|0) install_ui=false ;;
    *) log_error "Use true or false for ALBUS_FRONTEND__ENABLED."; exit 1 ;;
esac

check_frontend() (
    if [[ ! -f "$FRONTEND_DIR/package.json" ]]; then
        log_error "Missing frontend/package.json. Restore the frontend project first."
        exit 1
    fi
    cd "$FRONTEND_DIR"
    if ! command -v node >/dev/null || ! command -v npm >/dev/null; then
        log_error "Install Node.js with npm inside Linux/WSL (recommended: Node 24)."
        exit 1
    fi
    log_info "Node $(node --version) | npm $(npm --version)"
    node - <<'NODE'
const pkg = require("./package.json");
if (process.platform === "win32") {
    throw new Error("Use Linux Node.js and npm inside WSL.");
}
if (!pkg.scripts?.build) {
    throw new Error("Define a build script in frontend/package.json.");
}
if (!pkg.devDependencies?.vite && !pkg.dependencies?.vite) {
    throw new Error("Declare vite in frontend/package.json for scripts/run.sh.");
}
NODE
)

if [[ "$install_ui" == true ]]; then
    check_frontend
    for file in package.json package-lock.json next.config.mjs; do
        if [[ ! -f "$PROJECT_ROOT/docs/$file" ]]; then
            log_error "Missing docs/$file. Restore the Albus documentation directory."
            exit 1
        fi
    done
fi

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

print_section "4. Verifying backend installation"
check_packages || { log_error "Local Albus packages are missing or not editable."; exit 1; }
uv pip check --python "$PYTHON"
"$PYTHON" -c 'import dotenv, uvicorn'
log_success "Albus installed in backend/.venv with $("$PYTHON" --version)"

if [[ "$install_ui" == true ]]; then
    print_section "5. Installing frontend dependencies"
    (
        cd "$FRONTEND_DIR"
        # Vite, TypeScript and native build tools may be dev or optional dependencies.
        npm_args=(--include=dev --include=optional --engine-strict --no-fund)
        if [[ -f package-lock.json || -f npm-shrinkwrap.json ]]; then
            log_info "Installing the locked dependency tree with npm ci..."
            npm ci "${npm_args[@]}"
        else
            log_info "Creating frontend/package-lock.json with npm install..."
            npm install --package-lock=true "${npm_args[@]}"
            log_info "Commit frontend/package-lock.json for reproducible installs."
        fi

        print_section "6. Verifying frontend installation"
        vite_entry="node_modules/vite/bin/vite.js"
        if [[ ! -f "$vite_entry" ]]; then
            log_error "Missing frontend/$vite_entry required by scripts/run.sh."
            exit 1
        fi
        node "$vite_entry" --version
        npm run build
    )
    log_success "Frontend dependencies installed and build verified."

    print_section "7. Installing and building the documentation"
    (
        cd "$PROJECT_ROOT/docs"
        npm ci --include=dev --include=optional --engine-strict --no-fund
        NEXT_TELEMETRY_DISABLED=1 npm run build
        [[ -f .next/BUILD_ID ]] || { log_error "Missing docs build output."; exit 1; }
    )
    log_success "Fumadocs installed and built for /docs."
else
    log_info "Skipped frontend and documentation installation. Use ALBUS_FRONTEND__ENABLED=false when running."
fi

log_info "Set ENV in the root .env or process environment, then run ./albus.sh run."
if declare -F print_footer >/dev/null; then print_footer; fi

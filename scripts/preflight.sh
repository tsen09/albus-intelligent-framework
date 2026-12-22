#!/usr/bin/env bash
# Albus | Development and CI checks for the Python backend, Vite client and Fumadocs.
# Run in a trusted checkout. Tests and npm scripts execute project code.
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
DOCS="$ROOT/docs"
BIN="$BACKEND/.venv/bin"
PY="$BIN/python"

usage() {
    cat <<'HELP'
Usage: bash scripts/preflight.sh [options]
  --backend-only    Check the Python backend
  --frontend-only   Check the Vite client
  --docs-only       Check the Fumadocs project
                    Repository checks always run
  --offline         Skip registry audits and request offline tool operation
  --coverage        Run pytest with pytest-cov and a terminal coverage report
  --fail-fast       Stop after the first failed check
  -h, --help        Show help

Default: check all three services, scripts, tracked secrets and workflow security.
ALBUS_FRONTEND__ENABLED=false selects backend-only unless a scope flag is used.
No server startup, package installation or automatic fixes. Builds and tests
can write generated files. Registry audits send dependency metadata externally.
Use an isolated test database. ENV defaults to testing for backend tests.
Exit: 0 selected checks passed, 1 checks failed, 2 invalid invocation.
HELP
}
scope=all
offline=false
coverage=false
fast=false
for arg in "$@"; do
    case "$arg" in
        --backend-only|--frontend-only|--docs-only)
            if [[ "$scope" != all && "$scope" != "$arg" ]]; then
                echo "Choose only one scope." >&2; exit 2
            fi
            scope="$arg" ;;
        --offline) offline=true ;;
        --coverage) coverage=true ;;
        --fail-fast) fast=true ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown argument: $arg" >&2; usage >&2; exit 2 ;;
    esac
done
if [[ "$scope" == all ]]; then
    case "${ALBUS_FRONTEND__ENABLED:-true}" in
        false|False|FALSE|0) scope=--backend-only ;;
        true|True|TRUE|1) ;;
        *) echo 'Invalid ALBUS_FRONTEND__ENABLED.' >&2; exit 2 ;;
    esac
fi
if [[ "$scope" == --*-only && "$scope" != --backend-only && "$coverage" == true ]]; then
    echo '--coverage requires backend checks.' >&2; exit 2
fi

if [[ -f "$SCRIPT_DIR/lib/common.sh" ]]; then
    source "$SCRIPT_DIR/lib/common.sh"
fi
if ! declare -F print_section >/dev/null; then
    print_section() { printf '\n=== %s ===\n' "$1"; }
fi
if declare -F print_banner >/dev/null; then print_banner "Albus - Development Preflight"; fi

passed=0
failed=()
skipped=()
summary() {
    printf '\nPreflight | %d passed | %d failed | %d skipped | %ds\n' \
        "$passed" "${#failed[@]}" "${#skipped[@]}" "$SECONDS"
    if (( ${#failed[@]} )); then printf '  FAILED: %s\n' "${failed[@]}"; fi
    if (( ${#skipped[@]} )); then printf '  SKIPPED: %s\n' "${skipped[@]}"; fi
    if declare -F print_footer >/dev/null; then print_footer; fi
}
check() {
    local title="$1" code
    shift
    printf '\n[RUN] %s\n' "$title"
    if "$@"; then
        passed=$((passed+1))
        printf '[PASS] %s\n' "$title"
    else
        code=$?
        failed+=("$title")
        printf '[FAIL] %s (exit %d)\n' "$title" "$code" >&2
        if [[ "$fast" == true ]]; then summary; exit 1; fi
    fi
}
skip() { skipped+=("$1"); printf '[SKIP] %s\n' "$1"; }
require_files() {
    local path result=0
    for path in "$@"; do
        if [[ ! -f "$path" ]]; then printf 'Missing: %s\n' "$path" >&2; result=1; fi
    done
    return "$result"
}
at() ( cd "$1" || exit 1; shift; "$@" )
backend_tool() {
    if [[ ! -x "$BIN/$1" ]]; then
        printf 'Missing backend dev tool: %s. Check backend dev dependencies and setup.\n' "$1" >&2
        return 1
    fi
    at "$BACKEND" "$BIN/$1" "${@:2}"
}
if [[ "$offline" == true ]]; then
    export UV_OFFLINE=1 npm_config_offline=true
fi
export UV_PROJECT_ENVIRONMENT="$BACKEND/.venv" UV_PYTHON_DOWNLOADS=never
export ALBUS_CONFIG_DIR="${ALBUS_CONFIG_DIR:-$BACKEND/config}"
[[ "$ALBUS_CONFIG_DIR" == /* ]] || export ALBUS_CONFIG_DIR="$ROOT/$ALBUS_CONFIG_DIR"

print_section "Repository and automation"
check "Shared shell utilities" require_files scripts/lib/common.sh
shopt -s nullglob
for file in albus.sh scripts/*.sh scripts/lib/*.sh; do
    check "Bash syntax: $file" bash -n "$file"
done
if command -v shellcheck >/dev/null; then
    check "ShellCheck" shellcheck --severity=error albus.sh scripts/*.sh scripts/lib/*.sh
else
    skip "ShellCheck unavailable"
fi

if [[ "$scope" == all || "$scope" == --backend-only ]]; then
    print_section "Backend installation and configuration"
    check "Backend manifests" require_files backend/pyproject.toml backend/uv.lock \
        backend/packages/albus-shared/pyproject.toml backend/packages/albus-harness/pyproject.toml
    check "uv" uv --version
    check "Lockfile freshness" at "$BACKEND" uv lock --check
    if [[ -x "$PY" ]]; then
        check "Python and local editable packages" at "$BACKEND" "$PY" - <<'PY'
import json, sys
from importlib.metadata import distribution
from pathlib import Path
print(sys.version.split()[0])
if sys.version_info < (3, 13):
    sys.exit("Python 3.13+ required")
for name in ("albus-shared", "albus-harness"):
    meta = json.loads(distribution(name).read_text("direct_url.json") or "{}")
    if (meta.get("url", "").rstrip("/") != Path("packages",name).resolve().as_uri()
            or not meta.get("dir_info", {}).get("editable")):
        sys.exit(f"Expected editable installation of packages/{name}")
import dotenv, fastapi, uvicorn
from albus.shared.config import get_settings
PY
        check "Installed dependency compatibility" at "$BACKEND" uv pip check --python "$PY"
        check "TOML syntax and server settings" "$PY" - <<'PY'
import os, sys, tomllib
from pathlib import Path
directory = Path(os.environ["ALBUS_CONFIG_DIR"])
if not (directory/"development.toml").exists() and (directory/"global").is_dir():
    directory /= "global"
if not (directory/"development.toml").is_file():
    sys.exit(f"Missing {directory}/development.toml")
docs = {}
for path in sorted(directory.glob("*.toml")):
    try:
        docs[path.stem] = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        sys.exit(f"Cannot parse {path}")
for stage in ("development", "testing", "staging", "production"):
    if stage not in docs:
        continue
    def section(name):
        parts = [doc.get(name,{}) for doc in (docs.get("base",{}),docs[stage])]
        if not all(isinstance(p,dict) for p in parts):
            sys.exit(f"{stage}: expected [{name}]")
        return parts[0] | parts[1]
    app, ui = section("application"), section("frontend")
    for name, data in (("application",app), ("frontend",ui)):
        if "host" in data and (not isinstance(data["host"],str) or not data["host"].strip()):
            sys.exit(f"{stage}: invalid {name}.host")
        if "port" in data and (type(data["port"]) is not int or not 1 <= data["port"] <= 65535):
            sys.exit(f"{stage}: invalid {name}.port")
    for value in (app.get("reload",False),ui.get("enabled",False)):
        if type(value) is not bool:
            sys.exit(f"{stage}: expected boolean reload/enabled")
    if ui.get("enabled",stage=="development") and app.get("port",8000)==ui.get("port",3000):
        sys.exit(f"{stage}: backend and frontend ports coincide")
    print(f"Checked {stage}.toml")
PY
        print_section "Backend quality and tests"
        check "Ruff lint" backend_tool ruff check .
        check "Ruff format" backend_tool ruff format --check .
        check "Pyright" backend_tool pyright --pythonpath "$PY"
        test_args=()
        if [[ "$coverage" == true ]]; then test_args+=(--cov=. --cov-report=term-missing); fi
        ENV="${ALBUS_TEST_ENV:-testing}" check "Pytest" backend_tool pytest "${test_args[@]}"
        sources=()
        for dir in app src packages; do
            if [[ -d "$BACKEND/$dir" ]]; then sources+=("$dir"); fi
        done
        if (( ${#sources[@]} )); then
            check "Radon complexity report" backend_tool radon cc -s -n B "${sources[@]}"
            check "Radon maintainability report" backend_tool radon mi -s -n B "${sources[@]}"
        fi
        if [[ "$offline" == true ]]; then skip "Python registry audit (offline)"
        else check "Python dependency audit" backend_tool pip-audit --local
        fi
    else
        check "backend/.venv/bin/python missing or not executable. Run ./albus.sh setup" false
        skip "Backend checks requiring the virtual environment"
    fi
fi

# Dry-run in a disposable directory. Use a separate copy of the manifests
# so npm ci cannot clean the developer's node_modules.
check_npm_lock() (
    cd "$1" || exit 1
    local tmp lock=package-lock.json
    if [[ -f npm-shrinkwrap.json ]]; then lock=npm-shrinkwrap.json; fi
    require_files package.json "$lock" || exit 1
    tmp="$(mktemp -d)" || exit 1
    trap 'rm -rf -- "$tmp"' EXIT
    cp package.json "$lock" "$tmp/" || exit 1
    if [[ -f .npmrc ]]; then cp .npmrc "$tmp/" || exit 1; fi
    cd "$tmp" || exit 1
    npm ci --dry-run --ignore-scripts --include=dev --include=optional \
        --no-audit --no-fund --engine-strict
)
has_script() {
    at "$FRONTEND" node -e 'process.exit(require("./package.json").scripts?.[process.argv[1]] ? 0 : 1)' "$1"
}
run_script() { at "$FRONTEND" env CI=true npm run "$1"; }
if [[ "$scope" == all || "$scope" == --frontend-only ]]; then
    print_section "Frontend dependencies, quality and build"
    check "Frontend manifest" require_files frontend/package.json
    check "Node.js" node --version
    check "npm" npm --version
    if [[ -f "$FRONTEND/package.json" ]] && command -v node >/dev/null && command -v npm >/dev/null; then
        check "npm lockfile consistency" check_npm_lock "$FRONTEND"
        check "Installed npm dependencies" at "$FRONTEND" npm ls --depth=0 --include=dev
        check "Local Vite entry point" at "$FRONTEND" node node_modules/vite/bin/vite.js --version
        check "React and assistant-ui" at "$FRONTEND" node -e \
            'for (const name of ["react","react-dom","@assistant-ui/react"]) require.resolve(name)'
        if has_script lint; then check "Frontend lint" run_script lint
        else skip "No npm lint script"; fi
        if has_script typecheck; then check "TypeScript" run_script typecheck
        elif has_script type-check; then check "TypeScript" run_script type-check
        elif [[ -f "$FRONTEND/tsconfig.json" ]]; then
            check "TypeScript project build" at "$FRONTEND" node node_modules/typescript/bin/tsc -b
        else skip "No TypeScript project or typecheck script"; fi
        if has_script test:ci; then check "Frontend tests" run_script test:ci
        elif has_script test; then check "Frontend tests" run_script test
        else skip "No npm test:ci or test script"; fi
        check "Frontend production build" run_script build
        if [[ "$offline" == true ]]; then skip "npm registry audit (offline)"
        else check "npm dependency audit" at "$FRONTEND" npm audit --include=dev
        fi
    else
        skip "Frontend checks requiring Node.js, npm and package.json"
    fi
fi

if [[ "$scope" == all || "$scope" == --docs-only ]]; then
    print_section "Fumadocs dependencies, content and build"
    check "Documentation project" require_files docs/package.json docs/package-lock.json \
        docs/next.config.mjs docs/source.config.ts docs/app/layout.tsx \
        'docs/app/[[...slug]]/page.tsx' docs/app/search/route.ts docs/content/docs/index.mdx
    check "Docs Node.js" node --version
    check "Docs npm" npm --version
    if [[ -f "$DOCS/package.json" ]] && command -v node >/dev/null && command -v npm >/dev/null; then
        check "Docs lockfile consistency" check_npm_lock "$DOCS"
        check "Installed docs dependencies" at "$DOCS" npm ls --depth=0 --include=dev
        check "Next.js entry point" at "$DOCS" node node_modules/next/dist/bin/next --version
        check "Documentation navigation" at "$DOCS" node --input-type=module - <<'NODE'
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
function checkPages(dir) {
    const meta = JSON.parse(readFileSync(join(dir, "meta.json"), "utf8"));
    if (!Array.isArray(meta.pages) || !meta.pages.length) throw Error("Missing pages in " + dir);
    for (const entry of meta.pages) {
        if (entry.startsWith("---") || entry === "...") continue;
        const path = join(dir, entry);
        if (existsSync(join(path, "meta.json"))) checkPages(path);
        else if (!existsSync(path + ".mdx") && !existsSync(path + ".md")) {
            throw Error("No page for sidebar entry " + path);
        }
    }
}
checkPages("content/docs");
NODE
        check "Fumadocs production build" at "$DOCS" env CI=true NEXT_TELEMETRY_DISABLED=1 npm run build
        check "Documentation build output" require_files docs/.next/BUILD_ID
        if [[ "$offline" == true ]]; then skip "Docs npm registry audit (offline)"
        else check "Docs npm dependency audit" at "$DOCS" npm audit --include=dev
        fi
    else
        skip "Documentation checks requiring Node.js, npm and package.json"
    fi
fi

# Prefer tools in the backend environment, including for frontend-only runs.
repo_tool() {
    if [[ -x "$BIN/$1" ]]; then "$BIN/$1" "${@:2}"
    elif command -v "$1" >/dev/null; then "$@"
    else echo "Missing repository tool: $1" >&2; return 1; fi
}
scanner_python="$PY"
if [[ ! -x "$scanner_python" ]]; then scanner_python=python3; fi
scan_secrets() {
    local top
    top="$(git rev-parse --show-toplevel)" || return 1
    if [[ "$top" != "$ROOT" ]]; then echo "Expected Albus Git root." >&2; return 1; fi
    # Never echo scanner JSON or secret content. Match reviewed baseline hashes.
    repo_tool detect-secrets scan --no-verify | "$scanner_python" -c '
import json, sys
from pathlib import Path
try:
    current = json.load(sys.stdin)["results"]
    baseline = Path(".secrets.baseline")
    reviewed = json.loads(baseline.read_text())["results"] if baseline.is_file() else {}
    def keys(data):
        return {(p, item["type"], item["hashed_secret"])
                for p, items in data.items() for item in items}
    new = keys(current) - keys(reviewed)
except (OSError, ValueError, KeyError, TypeError, AttributeError):
    sys.exit("Invalid scan output or .secrets.baseline")
for path, kind, _ in sorted(new):
    print(f"Review potential secret in {path!r} ({kind})", file=sys.stderr)
sys.exit(1 if new else 0)'
}
print_section "Repository security"
check "Tracked files vs .secrets.baseline" scan_secrets
workflows=(.github/workflows/*.yml .github/workflows/*.yaml)
if (( ${#workflows[@]} )); then
    args=()
    if [[ "$offline" == true ]]; then args+=(--offline); fi
    check "GitHub Actions audit" repo_tool zizmor "${args[@]}" "${workflows[@]}"
else
    skip "No GitHub Actions workflows"
fi
summary
if (( ${#failed[@]} )); then exit 1; fi
exit 0

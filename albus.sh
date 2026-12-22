#!/usr/bin/env bash
# Albus | Modular Python Backend Framework and Reference Client
set -Eeuo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$PROJECT_ROOT/scripts"
SETUP_SCRIPT="$SCRIPTS_DIR/setup.sh"
RUN_SCRIPT="$SCRIPTS_DIR/run.sh"
PREFLIGHT_SCRIPT="$SCRIPTS_DIR/preflight.sh"
UNINSTALL_SCRIPT="$SCRIPTS_DIR/uninstall.sh"

if [[ ! -r "$SCRIPTS_DIR/lib/common.sh" ]]; then
    printf 'Albus requires %s\n' "$SCRIPTS_DIR/lib/common.sh" >&2
    exit 1
fi
source "$SCRIPTS_DIR/lib/common.sh"

show_help() {
    print_banner
    cat <<'HELP'
USAGE
  ./albus.sh <command> [options]

COMMANDS
  setup      -s, --setup       Install backend, frontend and documentation dependencies
  run            --run         Start FastAPI, Vite and Fumadocs when the UI is enabled
  preflight  -p, --preflight   Run development and CI checks
  remove     -r, --remove      Remove local environments and generated files
  uninstall      --uninstall   Alias for remove
  version    -v, --version     Show the backend project version
  help       -h, --help        Show this help

OPTIONS
  preflight   --backend-only | --frontend-only | --docs-only
              --offline, --coverage, --fail-fast, -h, --help
  remove      -n, --dry-run   Preview cleanup
              -y, --yes       Skip confirmation
              -h, --help      Show cleanup help

EXAMPLES
  ./albus.sh setup
  ./albus.sh run
  ENV=testing ALBUS_FRONTEND__ENABLED=false ./albus.sh run
  ./albus.sh preflight --docs-only --offline
  ./albus.sh preflight --backend-only --coverage
  ./albus.sh remove --dry-run

ENV can be development, testing, staging or production.
Set ALBUS_FRONTEND__ENABLED=false for backend-only setup, run or preflight.
Set ALBUS_DOCS_MODE=dev for live editing or start for the built site (default).
ALBUS_DOCS_PORT defaults to 3001. Open /docs on the frontend port.
Removal covers all three services regardless of ENV.
HELP
}

usage_error() {
    printf '%s\nRun ./albus.sh help for usage.\n' "$1" >&2
    exit 2
}

prepare_permissions() {
    local file
    for file in "$@"; do
        if [[ -f "$file" && ! -L "$file" && ! -x "$file" ]]; then
            chmod u+x -- "$file" || printf 'Could not set execute permission on %s. Use bash to launch it.\n' "$file" >&2
        fi
    done
}

execute_script() {
    local script="$1"
    shift
    if [[ ! -f "$script" || ! -r "$script" ]]; then
        log_error "Missing or unreadable script: $script" >&2
        exit 1
    fi
    # Preserve argument boundaries, signals and the child exit status.
    exec bash "$script" "$@"
}

show_version() {
    local metadata="$PROJECT_ROOT/backend/pyproject.toml" python
    if [[ ! -r "$metadata" ]]; then
        log_error "Cannot read $metadata" >&2
        exit 1
    fi
    for python in "$PROJECT_ROOT/backend/.venv/bin/python" python3.13 python3 python; do
        if "$python" -c 'import tomllib' >/dev/null 2>&1; then
            "$python" - "$metadata" <<'PY'
import sys
import tomllib

try:
    with open(sys.argv[1], "rb") as stream:
        version = tomllib.load(stream)["project"]["version"]
except (OSError, ValueError, KeyError, TypeError):
    sys.exit("Cannot read a static [project].version from backend/pyproject.toml.")
print(f"Albus v{version}")
PY
            return
        fi
    done
    log_error "Version lookup requires Python 3.11+. Run bash albus.sh setup first." >&2
    exit 1
}

remove_local() {
    # uninstall.sh owns confirmation. Never pass preview flags to a legacy
    # remove.sh that might silently ignore them and delete files.
    if [[ -e "$UNINSTALL_SCRIPT" || ! -f "$SCRIPTS_DIR/remove.sh" ]]; then
        execute_script "$UNINSTALL_SCRIPT" "$@"
    fi
    if (( $# == 0 )); then
        local response
        if [[ ! -t 0 ]]; then
            log_error "Interactive confirmation required. Use remove --yes to proceed." >&2
            exit 1
        fi
        if ! read -r -p 'Run legacy remove.sh to uninstall Albus? [y/N] ' response ||
           [[ ! "$response" =~ ^[Yy]([Ee][Ss])?$ ]]; then
            log_info "Uninstallation cancelled."
            exit 0
        fi
    elif [[ $# != 1 || ( "$1" != --yes && "$1" != -y ) ]]; then
        usage_error "Legacy remove.sh supports only -y or --yes. Install scripts/uninstall.sh for preview."
    fi
    execute_script "$SCRIPTS_DIR/remove.sh"
}

main() {
    local action="${1-help}"
    if (( $# )); then shift; fi
    case "$action" in
        setup|--setup|-s)
            (( $# == 0 )) || usage_error "Setup takes no additional arguments."
            prepare_permissions "$PROJECT_ROOT/albus.sh" "$SETUP_SCRIPT" "$RUN_SCRIPT" \
                "$PREFLIGHT_SCRIPT" "$UNINSTALL_SCRIPT"
            execute_script "$SETUP_SCRIPT"
            ;;
        run|--run)
            (( $# == 0 )) || usage_error "Run takes no arguments. Set ENV before the command."
            execute_script "$RUN_SCRIPT"
            ;;
        preflight|--preflight|-p) execute_script "$PREFLIGHT_SCRIPT" "$@" ;;
        remove|--remove|-r|uninstall|--uninstall) remove_local "$@" ;;
        help|--help|-h)
            (( $# == 0 )) || usage_error "Help takes no arguments."
            show_help
            ;;
        version|--version|-v)
            (( $# == 0 )) || usage_error "Version takes no arguments."
            show_version
            ;;
        *) usage_error "Unknown command: $action" ;;
    esac
}

main "$@"

#!/usr/bin/env bash
# Albus | Remove local backend, frontend and Fumadocs installations.
set -Eeuo pipefail

SCRIPT_DIR="$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -P -- "$SCRIPT_DIR/.." && pwd)"
source "$SCRIPT_DIR/lib/common.sh"

if ! declare -F print_section >/dev/null; then
    print_section() { log_info "$1"; }
fi

AUTO_CONFIRM=false
DRY_RUN=false

show_help() {
    print_banner
    cat <<'HELP'
Usage: ./albus.sh --remove [options]
       bash scripts/uninstall.sh [options]

  -n, --dry-run   List existing cleanup targets without deleting anything
  -y, --yes       Skip confirmation
  -h, --help      Show this help

Stop Albus before uninstalling. All three services are cleaned regardless of ENV.
Documentation source, configuration and lockfiles are preserved.
HELP
}

parse_arguments() {
    local arg
    for arg in "$@"; do
        case "$arg" in
            -n|--dry-run) DRY_RUN=true ;;
            -y|--yes) AUTO_CONFIRM=true ;;
            -h|--help) show_help; exit 0 ;;
            *) log_error "Unknown option: $arg"; show_help; exit 1 ;;
        esac
    done
}

validate_project() {
    local service
    if [[ "$PROJECT_ROOT" == / || "$SCRIPT_DIR" != "$PROJECT_ROOT/scripts" ]]; then
        log_error "Run this script from the Albus scripts directory."
        exit 1
    fi
    # Never traverse symlinked service roots, even when only one is installed.
    for service in backend frontend docs; do
        if [[ -L "$PROJECT_ROOT/$service" ]]; then
            log_error "Refusing cleanup through a symlinked $service directory."
            exit 1
        fi
    done
    if [[ ! -f "$PROJECT_ROOT/backend/pyproject.toml" &&
          ! -f "$PROJECT_ROOT/frontend/package.json" ]]; then
        log_error "No Albus backend or frontend project manifest found."
        exit 1
    fi
}

confirm_uninstallation() {
    local response
    if [[ "$DRY_RUN" == true ]]; then
        log_info "Preview only. No files will be removed."
        return 0
    fi

    printf '\nProject: %s\n' "$PROJECT_ROOT"
    printf '%s\n' \
        'Stop FastAPI, Vite and Fumadocs before continuing.' \
        'Removes backend/.venv, frontend/node_modules, generated builds,' \
        'frontend coverage, docs/node_modules, .next, .source and caches.' \
        'Keeps source, Git history, .env, settings, lockfiles and global tools.'
    if [[ "$AUTO_CONFIRM" == true ]]; then
        log_info "Confirmation skipped (--yes)."
        return 0
    fi
    if [[ ! -t 0 ]]; then
        log_error "Interactive confirmation required. Use --yes or --dry-run."
        exit 1
    fi
    if ! read -r -p "Remove the local Albus installation? [y/N] " response; then
        log_info "No confirmation received. Cancelled."
        exit 0
    fi
    case "$response" in
        [yY]|[yY][eE][sS]) return 0 ;;
        *) log_info "Uninstallation cancelled."; exit 0 ;;
    esac
}

clean_target() {
    local relative="$1" kind="${2:-directory}"
    local path="$PROJECT_ROOT/$relative"
    if [[ ! -L "$path" ]]; then
        if [[ "$kind" == file ]]; then
            [[ -f "$path" ]] || return 0
        else
            [[ -d "$path" ]] || return 0
        fi
    fi
    if [[ "$DRY_RUN" == true ]]; then
        printf '  %s\n' "$path"
        return 0
    fi
    # No trailing slash: a linked target is unlinked without following it.
    if [[ "$kind" == file || -L "$path" ]]; then
        rm -f -- "$path" || { log_error "Cannot remove $relative"; return 1; }
    else
        rm -rf -- "$path" || { log_error "Cannot remove $relative"; return 1; }
    fi
    log_success "Removed $relative"
}

clean_python_caches() {
    local -a action=(-print)
    if [[ "$DRY_RUN" == false ]]; then
        action=(-exec rm -rf -- '{}' +)
    fi
    # Skip other environments, dependencies, protected trees and build
    # directories already handled by clean_target. Do not follow symlinks.
    if ! find -P "$PROJECT_ROOT" -type d \( \
        -name .git -o -name .github -o -name .idea -o -name .vscode -o \
        -name .venv -o -name venv -o -name node_modules -o \
        -name frontend -o -name docs -o -name .docs -o -name build -o -name dist \
    \) -prune -o -type d \( \
        -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache -o \
        -name .mypy_cache -o -name '*.egg-info' \
    \) -prune "${action[@]}"; then
        log_error "Failed to process generated Python artifacts."
        return 1
    fi
}

main() {
    local target
    parse_arguments "$@"
    validate_project
    confirm_uninstallation

    print_section "1. Backend environment and Python build artifacts"
    for target in backend/.venv backend/build backend/dist build dist; do
        clean_target "$target"
    done
    clean_python_caches

    print_section "2. Frontend dependencies and generated artifacts"
    for target in frontend/node_modules frontend/dist frontend/.vite \
                  frontend/.vite-temp frontend/coverage; do
        clean_target "$target"
    done
    # Vite's standard TypeScript caches under node_modules went with it.
    for target in "$PROJECT_ROOT"/frontend/*.tsbuildinfo; do
        clean_target "${target#"$PROJECT_ROOT"/}" file
    done

    print_section "3. Fumadocs dependencies and generated artifacts"
    # Only clean this project's docs installation, never an unrelated docs tree.
    if [[ -f "$PROJECT_ROOT/docs/package.json" && -f "$PROJECT_ROOT/docs/source.config.ts" ]]; then
        for target in docs/node_modules docs/.next docs/.source; do
            clean_target "$target"
        done
        clean_target docs/next-env.d.ts file
        for target in "$PROJECT_ROOT"/docs/*.tsbuildinfo; do
            clean_target "${target#"$PROJECT_ROOT"/}" file
        done
    else
        log_info "No Fumadocs project found. Skipping documentation cleanup."
    fi

    if [[ "$DRY_RUN" == true ]]; then
        log_info "Preview complete. No files were removed."
    else
        log_success "Albus local installation removed."
        log_info "Run ./albus.sh setup to reinstall."
    fi
    if declare -F print_footer >/dev/null; then print_footer; fi
}

main "$@"

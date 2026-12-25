#!/bin/sh
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# excession uninstaller for Linux and macOS.
set -eu

DATA_DIR="${EXCESSION_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/excession}"
BIN_DIR="${EXCESSION_BIN_DIR:-$HOME/.local/bin}"
CONFIG_DIR="${EXCESSION_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/excession}"
PURGE=0

for arg in "$@"; do
    case "$arg" in
        --purge) PURGE=1 ;;
        -h|--help)
            printf 'Usage: %s [--purge]\n' "$0"
            printf '  --purge  Also remove saved hardware profile (%s)\n' "$CONFIG_DIR"
            exit 0
            ;;
        *)
            printf 'Unknown option: %s\n' "$arg" >&2
            exit 2
            ;;
    esac
done

# Data-folder guard (D-053, same rule as install.sh): a non-empty data folder is removed only if it holds
# a excession install (excession/__init__.py). Anything else (a user folder, $HOME, /) is refused before any change.
if [ -d "$DATA_DIR" ] && [ -n "$(ls -A "$DATA_DIR" 2>/dev/null)" ] && [ ! -f "${DATA_DIR}/excession/__init__.py" ]; then
    printf 'Error: Refusing to remove %s: it is not empty and holds no excession install (no excession/__init__.py). Nothing was changed.\n' "$DATA_DIR" >&2
    exit 1
fi

is_managed_launcher() {
    [ -f "$1" ] && [ ! -L "$1" ] && (
        grep -qF '# Managed by excession install.sh' "$1" 2>/dev/null ||
        grep -qF 'EXC_DATA_DIR=' "$1" 2>/dev/null
    )
}

for cmd in excession exc; do
    if [ -e "${BIN_DIR}/${cmd}" ] || [ -L "${BIN_DIR}/${cmd}" ]; then
        if is_managed_launcher "${BIN_DIR}/${cmd}"; then
            rm -f "${BIN_DIR:?}/${cmd:?}"
            printf 'Removed %s/%s\n' "$BIN_DIR" "$cmd"
        else
            printf 'Kept %s/%s (not managed by excession install.sh).\n' "$BIN_DIR" "$cmd"
        fi
    fi
done


if [ -f "${DATA_DIR}/excession/__init__.py" ]; then
    rm -rf "${DATA_DIR:?}"
    printf 'Removed %s\n' "$DATA_DIR"
elif [ -d "$DATA_DIR" ]; then
    rmdir "$DATA_DIR" 2>/dev/null && printf 'Removed %s\n' "$DATA_DIR"
fi

if [ "$PURGE" -eq 1 ]; then
    if [ -d "$CONFIG_DIR" ]; then
        rm -rf "$CONFIG_DIR"
        printf 'Removed %s\n' "$CONFIG_DIR"
    fi
elif [ -d "$CONFIG_DIR" ]; then
    printf 'Kept config/hardware profile in %s (re-run with --purge to remove).\n' "$CONFIG_DIR"
fi

printf 'excession uninstalled.\n'

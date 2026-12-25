#!/bin/sh
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# excession 0.1 installer for Linux and macOS (any CPU, Python 3.10+ stdlib only).
#
# Run from a clone:
#   ./install.sh
# Or directly over HTTPS:
#   curl -fsSL https://raw.githubusercontent.com/muratagenc/excession/main/install.sh | sh
set -eu

REPO="${EXCESSION_REPO:-muratagenc/excession}"
REF="${EXCESSION_REF:-main}"
DATA_DIR="${EXCESSION_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/excession}"
BIN_DIR="${EXCESSION_BIN_DIR:-$HOME/.local/bin}"
FORCE="${EXCESSION_FORCE:-0}"
TUNE_MODE="${EXCESSION_TUNE:-}"

for arg in "$@"; do
    case "$arg" in
        --force|-f) FORCE=1 ;;
        --yes) TUNE_MODE=yes ;;
        --no) TUNE_MODE=no ;;
        -h|--help)
            printf 'Usage: %s [--force] [--yes|--no]\n' "$0"
            printf '  --force  Overwrite an existing %s/excession not managed by install.sh\n' "$BIN_DIR"
            printf '  --yes    Apply every exc tune suggestion without asking\n'
            printf '  --no     Show exc tune suggestions but change nothing\n'
            exit 0
            ;;
        *)
            printf 'Unknown option: %s\n' "$arg" >&2
            exit 2
            ;;
    esac
done

is_managed_launcher() {
    [ -f "$1" ] && [ ! -L "$1" ] && (
        grep -qF '# Managed by excession install.sh' "$1" 2>/dev/null ||
        grep -qF 'EXC_DATA_DIR=' "$1" 2>/dev/null
    )
}

say() {
    printf '%s\n' "$*"
}

die() {
    printf 'error: %s\n' "$*" >&2
    exit 1
}

find_python() {
    for cand in "${EXCESSION_PYTHON:-}" python3 python; do
        [ -n "$cand" ] || continue
        if command -v "$cand" >/dev/null 2>&1; then
            py_path="$(command -v "$cand")"
            if "$py_path" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
                printf '%s' "$py_path"
                return 0
            fi
        fi
    done
    return 1
}

PY="$(find_python || true)"
if [ -z "$PY" ]; then
    die "Python 3.10 or newer is required. Install Python 3.10+ or download a standalone binary from https://github.com/${REPO}/releases"
fi

PY_VER="$("$PY" -c 'import platform; print(platform.python_version())')"
say "excession installer — using Python ${PY_VER} (${PY})"

TMP_DIR=""
cleanup() {
    if [ -n "$TMP_DIR" ] && [ -d "$TMP_DIR" ]; then
        rm -rf "$TMP_DIR"
    fi
}
trap cleanup EXIT INT TERM

resolve_source_dir() {
    if [ -n "${EXCESSION_SOURCE_DIR:-}" ] && [ -f "${EXCESSION_SOURCE_DIR}/excession/__main__.py" ]; then
        printf '%s' "$EXCESSION_SOURCE_DIR"
        return 0
    fi
    if [ -f "$0" ]; then
        script_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
        if [ -f "${script_dir}/excession/__main__.py" ]; then
            printf '%s' "$script_dir"
            return 0
        fi
    fi
    return 1
}

SRC_DIR="$(resolve_source_dir || true)"
if [ -z "$SRC_DIR" ]; then
    TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/excession-install.XXXXXX")"
    case "$REF" in
        v*) ARCHIVE_URL="https://github.com/${REPO}/archive/refs/tags/${REF}.tar.gz" ;;
        *)  ARCHIVE_URL="https://github.com/${REPO}/archive/refs/heads/${REF}.tar.gz" ;;
    esac
    ARCHIVE_FILE="${TMP_DIR}/excession.tar.gz"
    say "Downloading excession (${REF}) from ${ARCHIVE_URL} ..."
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL "$ARCHIVE_URL" -o "$ARCHIVE_FILE"
    elif command -v wget >/dev/null 2>&1; then
        wget -qO "$ARCHIVE_FILE" "$ARCHIVE_URL"
    else
        die "curl or wget is required to download excession (or clone the repo and run ./install.sh)"
    fi
    tar -xzf "$ARCHIVE_FILE" -C "$TMP_DIR"
    for cand in "${TMP_DIR}"/*; do
        if [ -f "${cand}/excession/__main__.py" ]; then
            SRC_DIR="$cand"
            break
        fi
    done
    [ -n "$SRC_DIR" ] || die "Downloaded archive did not contain excession/__main__.py"
fi

if [ -e "${BIN_DIR}/exc" ] || [ -L "${BIN_DIR}/exc" ]; then
    if ! is_managed_launcher "${BIN_DIR}/exc" && [ "$FORCE" != "1" ]; then
        die "Refusing to overwrite existing ${BIN_DIR}/exc (not managed by excession install.sh; e.g. pipx or standalone binary). Remove it or re-run with --force."
    fi
fi

# Data-folder guard (D-053): an existing, non-empty folder is replaced only if it holds a excession
# install (excession/__init__.py). Anything else (a user folder, $HOME, /) is refused before any change.
if [ -d "$DATA_DIR" ] && [ -n "$(ls -A "$DATA_DIR" 2>/dev/null)" ] && [ ! -f "${DATA_DIR}/excession/__init__.py" ]; then
    die "Refusing to install into ${DATA_DIR}: it is not empty and holds no excession install (no excession/__init__.py). Nothing was changed. Set EXCESSION_DATA_DIR to an empty or new folder."
fi

# Disk gate (D-049): the one check that stops the install, BEFORE anything is removed or copied.
# Need = 2 x the files we copy (room for Python's __pycache__) + 1 MiB for settings.
nearest_existing() {
    d="$1"
    while [ ! -d "$d" ] && [ "$d" != "/" ] && [ "$d" != "." ]; do d="$(dirname -- "$d")"; done
    printf '%s' "$d"
}
SRC_KB="$(du -sk "${SRC_DIR}/excession" "${SRC_DIR}/examples" 2>/dev/null | awk '{s += $1} END {print s + 0}')"
NEED_KB="${EXCESSION_MIN_FREE_KB:-$((SRC_KB * 2 + 1024))}"
FREE_KB="$(df -Pk "$(nearest_existing "$DATA_DIR")" 2>/dev/null | awk 'NR == 2 {print $4}')"
case "$FREE_KB" in
    ''|*[!0-9]*) say "warning: could not read free disk space for ${DATA_DIR}; continuing." ;;
    *)
        if [ "$FREE_KB" -lt "$NEED_KB" ]; then
            die "Not enough disk space for excession: ${FREE_KB} KiB free at $(nearest_existing "$DATA_DIR"), ${NEED_KB} KiB needed. Nothing was changed. Free some space or set EXCESSION_DATA_DIR to another disk."
        fi
        ;;
esac

mkdir -p "$DATA_DIR" "$BIN_DIR"
if [ -f "${DATA_DIR}/excession/__init__.py" ]; then
    rm -rf "${DATA_DIR:?}/excession" "${DATA_DIR:?}/examples"
elif [ -e "${DATA_DIR}/excession" ] || [ -e "${DATA_DIR}/examples" ]; then
    die "Refusing to delete ${DATA_DIR}/excession or ${DATA_DIR}/examples: not a excession install."
fi
cp -R "${SRC_DIR}/excession" "${DATA_DIR}/excession"
find "${DATA_DIR}/excession" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
if [ -d "${SRC_DIR}/examples" ]; then
    cp -R "${SRC_DIR}/examples" "${DATA_DIR}/examples"
fi
for meta in LICENSE NOTICE AUTHORS.md; do
    if [ -f "${SRC_DIR}/${meta}" ]; then
        cp "${SRC_DIR}/${meta}" "${DATA_DIR}/${meta}"
    fi
done
if [ -f "${SRC_DIR}/uninstall.sh" ]; then
    cp "${SRC_DIR}/uninstall.sh" "${DATA_DIR}/uninstall.sh"
    chmod 755 "${DATA_DIR}/uninstall.sh"
fi

sh_quote() {
    printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"
}

Q_DATA_DIR="$(sh_quote "$DATA_DIR")"
Q_PY="$(sh_quote "$PY")"

rm -f "${BIN_DIR}/exc"
cat > "${BIN_DIR}/exc" <<EOF
#!/bin/sh
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# Managed by excession install.sh
set -eu
EXC_DATA_DIR=${Q_DATA_DIR}
EXC_PY=${Q_PY}
if [ ! -x "\$EXC_PY" ]; then
    printf 'error: Python interpreter not found at %s (it may have moved or been updated). Re-run install.sh.\n' "\$EXC_PY" >&2
    exit 1
fi
export PYTHONPATH="\${EXC_DATA_DIR}\${PYTHONPATH:+:\$PYTHONPATH}"
exec "\$EXC_PY" -m excession "\$@"
EOF
chmod 755 "${BIN_DIR}/exc"



say "Installed excession to ${DATA_DIR}"
say "Launcher created at ${BIN_DIR}/exc"
say ""

# hw.json is created only if missing; an existing one is never changed (D-049).
"${BIN_DIR}/exc" hw --no-overwrite || true

# D-055: Excession compiles to native code with the system C compiler. Find one; never install one silently.
if command -v cc >/dev/null 2>&1 || command -v gcc >/dev/null 2>&1 || command -v clang >/dev/null 2>&1; then
    say "C compiler found: Excession programs will be compiled to native code."
else
    say "No C compiler found. Excession needs one to compile programs to native code (until then they run slower)."
    case "$(uname -s)" in
        Darwin) say "  Install it with: xcode-select --install" ;;
        *) if command -v apt-get >/dev/null 2>&1; then say "  Install it with: sudo apt install gcc"
           elif command -v dnf >/dev/null 2>&1; then say "  Install it with: sudo dnf install gcc"
           elif command -v pacman >/dev/null 2>&1; then say "  Install it with: sudo pacman -S gcc"
           else say "  Install gcc or clang with your package manager (see INSTALL.md, 'C compiler')."; fi ;;
    esac
fi

# exc tune (D-049). Under `curl ... | sh` stdin IS this script, so tune may only ever read the
# terminal (/dev/tty); without one it reports and changes nothing. It never fails the install.
say ""
# CI counts only if not "", 0, false or no, in any case (D-053; same rule as excession/settings.py is_ci).
IS_CI=1
case "$(printf '%s' "${CI:-}" | tr -d ' \t' | tr '[:upper:]' '[:lower:]')" in
    ''|0|false|no) IS_CI=0 ;;
esac
if [ -z "$TUNE_MODE" ] && [ "$IS_CI" = 0 ] && (exec </dev/tty) 2>/dev/null; then
    "${BIN_DIR}/exc" tune </dev/tty || say "warning: exc tune did not complete; run 'exc tune' later."
else
    EXCESSION_TUNE="$TUNE_MODE" "${BIN_DIR}/exc" tune </dev/null || say "warning: exc tune did not complete; run 'exc tune' later."
fi

case ":${PATH:-}:" in
    *":${BIN_DIR}:"*)
        say ""
        say "Ready! Try:"
        say "  exc ${DATA_DIR}/examples/hello.exc"
        ;;
    *)
        say ""
        say "Add ${BIN_DIR} to your PATH to run 'excession' from anywhere:"
        say "  bash/zsh: echo 'export PATH=\"${BIN_DIR}:\$PATH\"' >> ~/.profile"
        say "  zsh:      echo 'export PATH=\"${BIN_DIR}:\$PATH\"' >> ~/.zshrc"
        say "  fish:     fish_add_path ${BIN_DIR}"
        say ""
        say "Or run right now:"
        say "  ${BIN_DIR}/exc ${DATA_DIR}/examples/hello.exc"
        ;;
esac

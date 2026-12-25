#!/bin/sh
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# Usage: build-pkg.sh /path/to/standalone/exc OUTPUT.pkg
set -eu
[ "$#" -eq 2 ] || { echo "usage: $0 EXC OUTPUT.pkg" >&2; exit 2; }
VERSION="$(python3 -c 'from excession import __version__; print(__version__)')"
ROOT="$(mktemp -d "${TMPDIR:-/tmp}/exc-pkg.XXXXXX")"
trap 'rm -rf "$ROOT"' EXIT INT TERM
mkdir -p "$ROOT/usr/local/bin" "$ROOT/usr/local/share/doc/excession"
cp "$1" "$ROOT/usr/local/bin/exc"
chmod 755 "$ROOT/usr/local/bin/exc"
cp LICENSE NOTICE AUTHORS.md "$ROOT/usr/local/share/doc/excession/"
ARGS="--root $ROOT --identifier io.github.muratagenc.excession --version $VERSION"
if [ -n "${EXCESSION_MACOS_INSTALLER_IDENTITY:-}" ]; then
    # Signing hook: off unless Murat has installed and named a Developer ID Installer identity.
    pkgbuild $ARGS --sign "$EXCESSION_MACOS_INSTALLER_IDENTITY" "$2"
else
    pkgbuild $ARGS "$2"
fi
# Deliberately no postinstall hardware probe; CI/user smoke check is `exc --version && exc hw`.

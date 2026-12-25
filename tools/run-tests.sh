#!/usr/bin/env bash
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# Run the full exc test suite (gov-1 ruling E, D-053). Prints the test count; exits non-zero on any
# failure or error, or when no tests ran. Run from the project root (or any folder holding tests/).
set -uo pipefail
log="$(mktemp "${TMPDIR:-/tmp}/excession-tests.XXXXXX")"
trap 'rm -f "$log"' EXIT
rc=0
python3 -m unittest discover -s tests -t . >"$log" 2>&1 || rc=$?
grep -E '^(FAIL|ERROR):' "$log" || true
ran="$(sed -n 's/^Ran \([0-9][0-9]*\) tests\{0,1\} in.*/\1/p' "$log" | tail -n 1)"
result="$(grep -E '^(OK|FAILED)' "$log" | tail -n 1)"
skipped="$(printf '%s' "$result" | sed -n 's/.*skipped=\([0-9][0-9]*\).*/\1/p')"
echo "tests: ${ran:-0} ran, ${skipped:-0} skipped; result: ${result:-none}; rc=${rc}"
if [ "$rc" -eq 0 ] && [ "${ran:-0}" -eq 0 ]; then
    echo "error: no tests ran" >&2
    rc=1
fi
if [ "$rc" -ne 0 ]; then tail -n 40 "$log" >&2; fi
exit "$rc"

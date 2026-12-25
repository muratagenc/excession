#!/usr/bin/env python3
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Strict YAML check (D-017, D-052).

Local stdlib-only runs may lack PyYAML; then the check is skipped and says so. CI passes `--require`
(or sets EXCESSION_REQUIRE_YAML=1): a missing PyYAML, a parse error or zero files found is then a failure,
so "validated" can never mean "nothing was checked".
"""
from pathlib import Path
import os
import sys

args = [a for a in sys.argv[1:] if a != "--require"]
require = "--require" in sys.argv[1:] or os.environ.get("EXCESSION_REQUIRE_YAML") == "1"

try:
    import yaml  # CI installs PyYAML explicitly; never a excession runtime dependency.
except ImportError:
    if require:
        raise SystemExit("PyYAML unavailable but --require given: pip install pyyaml")
    print("PyYAML unavailable: strict YAML validation skipped locally, required in CI")
    raise SystemExit(0)

root = Path(args[0] if args else "rendered")
count = 0
for path in sorted(root.rglob("*.yaml")) + sorted(root.rglob("*.yml")):
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise SystemExit(f"{path}: invalid YAML: {exc}")
    if not isinstance(value, dict):
        raise SystemExit(f"{path}: expected a YAML mapping")
    count += 1
if require and count == 0:
    raise SystemExit(f"{root}: no YAML files found (--require)")
print(f"strict YAML parser validated {count} manifests")

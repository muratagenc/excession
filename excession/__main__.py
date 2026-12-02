# Copyright 2026 Murat A. Genc. Apache-2.0.
"""Excession 0.1 CLI: `./exc` and `python3 -m excession`.

Commands:
  exc run FILE.exc                    Compile and run a program
  exc check [--format=text|json] FILE Check a program without running it
  exc explain CODE                    Show plain-English help for an error code
  exc hw [--json] [--explain]         Detect hardware and save hw.json (D-019)
"""
from __future__ import annotations

import argparse
import json
import sys

from excession import __version__
from excession.compiler import check_file, run_file
from excession.diagnostics import ERROR_CATALOG, format_explain
from excession.hwprofile import (
    default_hw_path,
    detect_hardware,
    format_explain as format_hw_explain,
    format_summary as format_hw_summary,
    save_profile,
)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="exc",
        description="Excession 0.1 programming language toolchain (Python 3.10+ stdlib only).",
    )
    ap.add_argument("--version", action="version", version=f"excession {__version__}")
    sub = ap.add_subparsers(dest="cmd")

    p_run = sub.add_parser("run", help="Compile and run an Excession (.exc) file")
    p_run.add_argument("file", help="Path to a .exc source file")
    p_run.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Diagnostic output format on error (default: text)",
    )

    p_check = sub.add_parser("check", help="Check an Excession (.exc) file without running it")
    p_check.add_argument("file", help="Path to a .exc source file")
    p_check.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Diagnostic output format (text or json; D-025)",
    )

    p_exp = sub.add_parser("explain", help="Show detailed help for an error code (e.g. E012)")
    p_exp.add_argument("code", help="Error code such as E012 or E040")

    p_hw = sub.add_parser("hw", help="Detect CPU/SIMD/RAM/GPU/NPU hardware and save hw.json (D-019)")
    p_hw.add_argument("--json", action="store_true", help="Print the hw.json v1 profile as JSON")
    p_hw.add_argument("--explain", action="store_true", help="Show which device each construct uses")
    p_hw.add_argument("--no-save", action="store_true", help="Do not write hw.json to the config folder")

    return ap


def _ensure_utf8_streams() -> None:
    """Avoid cp1252/cp437 UnicodeEncodeError on Windows consoles/pipes."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def main(argv: list[str] | None = None) -> int:
    _ensure_utf8_streams()
    ap = build_parser()
    args = ap.parse_args(argv)

    if args.cmd is None:
        ap.print_help()
        return 0

    if args.cmd == "run":
        res = run_file(args.file, capture_stdout=False)
        if not res.ok:
            print(res.render_errors(args.format), file=sys.stderr)
            return 1
        return 0

    if args.cmd == "check":
        res = check_file(args.file)
        if not res.ok:
            out = res.render_errors(args.format)
            stream = sys.stdout if args.format == "json" else sys.stderr
            print(out, file=stream)
            return 1
        return 0

    if args.cmd == "explain":
        text = format_explain(args.code)
        if text is None:
            codes = ", ".join(sorted(ERROR_CATALOG.keys()))
            print(
                f"Unknown error code `{args.code}`. Available codes: {codes}",
                file=sys.stderr,
            )
            return 1
        print(text, end="")
        return 0

    if args.cmd == "hw":
        profile = detect_hardware()
        saved_path = None
        if not args.no_save:
            try:
                saved_path = save_profile(profile, default_hw_path())
            except OSError:
                saved_path = None
        if args.json:
            print(json.dumps(profile, indent=2, sort_keys=True))
            return 0
        if args.explain:
            print(format_hw_explain(profile), end="")
            return 0
        print(format_hw_summary(profile, saved_path=saved_path), end="")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())

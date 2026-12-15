# Copyright 2026 Murat A. Genc. Apache-2.0.
"""Excession 0.1 CLI: the `exc` command (`bin/exc`) and `python3 -m excession`.

Commands:
  exc run FILE.exc                    Compile and run a program
  exc check [--format=text|json] FILE Check a program without running it
  exc explain CODE                    Show plain-English help for an error code
  exc hw [--json] [--explain]         Detect hardware and save hw.json (D-019)
  exc tune [--yes|--no|--undo|--show|--json]
                                         Check this computer and offer excession speed settings (D-049)
  exc FILE.exc                        Run a program (the usual way; same as `exc run FILE.exc`)
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from excession import __version__
# perf-1 (D-051): command modules are imported inside the command that needs them (faster `exc run`).


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="excession",
        description="excession 0.1 programming language toolchain (Python 3.10+ stdlib only).",
    )
    ap.add_argument("--version", action="version", version=f"excession {__version__}")
    sub = ap.add_subparsers(dest="cmd")

    p_run = sub.add_parser("run", help="Compile and run an excession (.exc) file")
    p_run.add_argument("file", help="Path to a .exc source file")
    p_run.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Diagnostic output format on error (default: text)",
    )

    p_check = sub.add_parser("check", help="Check an excession (.exc) file without running it")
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
    p_hw.add_argument(
        "--no-overwrite",
        action="store_true",
        help="Create hw.json only if none exists; never change an existing one (used by installers, D-049)",
    )

    p_tune = sub.add_parser(
        "tune", help="Check CPU/GPU/RAM/disk/Python and offer excession settings; asks before any change (D-049)"
    )
    g = p_tune.add_mutually_exclusive_group()
    g.add_argument("--yes", action="store_true", help="Apply every suggested excession setting without asking")
    g.add_argument("--no", action="store_true", help="Only report; change nothing (wins over EXCESSION_TUNE=yes)")
    g.add_argument("--undo", action="store_true", help="Remove the newest settings file tune created")
    g.add_argument("--show", action="store_true", help="Show the settings excession uses now and where they come from")
    p_tune.add_argument("--json", action="store_true", help="Machine-readable report (never prompts)")

    return ap


def _ensure_utf8_streams() -> None:
    """Avoid cp1252/cp437 UnicodeEncodeError on Windows consoles/pipes."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


SOURCE_EXTENSIONS = (".exc",)


def _maybe_tune_hint() -> None:
    """D-053: decide from env vars and one stat() whether the tip can still be due, and import
    `excession.tune` (~12 ms, gov-1) only then. After the first tip the marker exists and run pays ~nothing."""
    try:
        from excession.settings import NO_WORDS, hint_marker, is_ci

        if is_ci(os.environ) or (os.environ.get("EXCESSION_TUNE") or "").strip().lower() in NO_WORDS:
            return
        if hint_marker().exists():
            return
        from excession.tune import first_run_hint

        first_run_hint()
    except Exception:
        return


def main(argv: list[str] | None = None) -> int:
    _ensure_utf8_streams()
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0].endswith(SOURCE_EXTENSIONS) and not argv[0].startswith("-"):
        argv = ["run", *argv]
    ap = build_parser()
    args = ap.parse_args(argv)

    if args.cmd is None:
        ap.print_help()
        return 0

    if args.cmd == "run":
        from excession.compiler import run_file

        if sys.stderr.isatty() and sys.stdin.isatty():  # the tip is interactive-only
            _maybe_tune_hint()
        res = run_file(args.file, capture_stdout=False)
        if not res.ok:
            print(res.render_errors(args.format), file=sys.stderr)
            return 1
        return 0

    if args.cmd == "check":
        from excession.compiler import check_file

        res = check_file(args.file)
        if not res.ok:
            out = res.render_errors(args.format)
            stream = sys.stdout if args.format == "json" else sys.stderr
            print(out, file=stream)
            return 1
        return 0

    if args.cmd == "explain":
        from excession.diagnostics import ERROR_CATALOG, format_explain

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
        from excession.hwprofile import (
            default_hw_path,
            detect_hardware,
            format_explain as format_hw_explain,
            format_summary as format_hw_summary,
            save_profile,
        )

        profile = detect_hardware()
        saved_path = None
        if not args.no_save:
            target = default_hw_path()
            if args.no_overwrite and target.exists():
                saved_path = None  # D-049: installers never change an existing hw.json
            else:
                try:
                    saved_path = save_profile(profile, target)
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

    if args.cmd == "tune":
        from excession.tune import main_tune

        return main_tune(args)

    return 2



if __name__ == "__main__":
    sys.exit(main())

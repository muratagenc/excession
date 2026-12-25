# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Excession 0.1 CLI: the `exc` command (`bin/exc`) and `python3 -m excession`.

Commands:
  exc FILE.exc [gcc-style flags]      Compile to native code (cached) and run it -- the usual way
  exc FILE.exc -o OUT [flags]         Write a native executable (like `gcc -o`), do not run
  exc build FILE.exc [-o OUT] [flags] Write a native executable
  flags (D-058, gcc meanings): -O0 -O1 -O2 (default) -O3 -Os -Ofast -march=X -mtune=X -g -Wall -Werror -j N -v
  exc run FILE.exc                    Same as `exc FILE.exc` (alias)
  exc check [--format=text|json] FILE Check a program without running it
  exc explain CODE                    Show plain-English help for an error code
  exc hw [--json] [--explain]         Detect hardware and save hw.json (D-019)
  exc tune [--yes|--no|--undo|--show|--json]
                                         Check this computer and offer excession speed settings (D-049)
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from excession import __version__
# perf-1 (D-051): command modules are imported inside the command that needs them (faster `exc run`).


OPT_ALIASES = {"0": "debug", "debug": "debug", "1": "default", "2": "default", "default": "default",
               "3": "max", "max": "max"}


def _add_opt_level(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "-O", "--optimize", default="default", type=lambda v: OPT_ALIASES.get(v.lower(), v),
        choices=("debug", "default", "max"), metavar="LEVEL",
        help="debug (-O0 -g), default (-O2), max (-O3 -march=native: every speed lever, this CPU only). "
             "Results are identical at every level. gcc spellings -O0 -O1 -O2 -O3 -Os -Ofast also work.",
    )


def _add_native_opts(p: argparse.ArgumentParser) -> None:
    _add_opt_level(p)
    p.add_argument("--verbose", action="store_true", help="Say how the program was compiled and run")
    p.add_argument("--backend", choices=("auto", "native", "python"), default=None,
                   help="auto (default): native code; python: the bootstrap path (temporary, D-055)")


GCC_FLAGS_HELP = (
    "gcc-style flags (same meanings as gcc; D-058): -O0 -O1 -O2 (default) -O3 -Os, -Ofast (opt-in: may change the "
    "last digits of Float results), -march=X (e.g. native), -mtune=X, -g, -Wall, -Werror, -o FILE, "
    "-j N (threads for parallel loops; accepted now, used from native-2c), -v (same as --verbose). "
    "`-O max` / `--optimize max` stay as aliases (-O3 -march=native)."
)
_ARCH_RE = __import__("re").compile(r"^[A-Za-z0-9_.+-]{1,64}$")


def split_gcc_flags(argv: list[str]) -> tuple[list[str], dict]:
    """Take gcc-style flags out of argv before argparse (argparse would read -O3 as `-O 3`, -march as `-m arch`).
    Returns (remaining argv, {"level": str|None, "extra": [..], "verbose": bool, "jobs": int|None})."""
    from excession.native import GCC_LEVELS

    rest: list[str] = []
    got: dict = {"level": None, "extra": [], "verbose": False, "jobs": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a[1:] in GCC_LEVELS:
            got["level"] = a[1:]
        elif a.startswith(("-march=", "-mtune=")):
            val = a.split("=", 1)[1]
            if not _ARCH_RE.match(val):
                raise SystemExit(f"exc: error: bad value in {a!r} (letters, digits, '_', '.', '+', '-' only)")
            got["extra"].append(a)
        elif a in ("-g", "-Wall", "-Werror"):
            if a not in got["extra"]:
                got["extra"].append(a)
        elif a == "-v":
            got["verbose"] = True
        elif a == "-j" or (a.startswith("-j") and a[2:].isdigit()):
            val = a[2:] if a != "-j" else (argv[i + 1] if i + 1 < len(argv) else "")
            if a == "-j":
                i += 1
            if not val.isdigit() or int(val) < 1:
                raise SystemExit("exc: error: -j needs a positive number of threads (e.g. -j 4)")
            got["jobs"] = int(val)
        else:
            rest.append(a)
        i += 1
    return rest, got


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="exc",
        description="Excession programming language: compile and run Excession (.exc) programs. "
                    "Run a program with `exc hello.exc`.",
        epilog=GCC_FLAGS_HELP,
    )
    ap.add_argument("--version", action="version", version=f"exc (Excession) {__version__}")
    sub = ap.add_subparsers(dest="cmd")

    p_run = sub.add_parser("run", help="Compile and run an Excession (.exc) file (alias of `exc FILE.exc`)",
                           epilog=GCC_FLAGS_HELP)
    p_run.add_argument("file", help="Path to a .exc source file")
    p_run.add_argument("-o", "--output", default=None, help="Write the native executable to OUT and do not run it")
    p_run.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Diagnostic output format on error (default: text)",
    )

    for p in (p_run,):
        _add_native_opts(p)
    p_build = sub.add_parser("build", help="Compile an Excession (.exc) file to a native executable",
                             epilog=GCC_FLAGS_HELP)
    p_build.add_argument("file", help="Path to a .exc source file")
    p_build.add_argument("-o", "--output", default=None, help="Output path (default: FILE without .exc)")
    _add_opt_level(p_build)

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


def _run_cli(args):
    """D-055: native code is how Excession runs; the bootstrap path is a marked, temporary fallback."""
    from excession.compiler import read_source_file, run_file

    backend = args.backend or (os.environ.get("EXCESSION_BACKEND") or "auto").strip().lower()
    if backend != "python":
        loaded = read_source_file(args.file)
        if isinstance(loaded, tuple):
            from excession import native

            file, src = loaded
            nat = native.prepare(src, file, args.optimize, extra=args.cc_extra)
            if nat.exe:
                if args.verbose:
                    print(f"[exc] native program ({'cached' if nat.cached else 'compiled'}, optimize={args.optimize}): "
                          f"{nat.exe}", file=sys.stderr)
                return native.run_native(nat.exe, src, file)
            if backend == "native":
                from excession.compiler import RunResult
                from excession.diagnostics import Diagnostic

                return RunResult(ok=False, diagnostics=[Diagnostic(
                    code="E060", message=f"Cannot compile this program to native code: {nat.reason}.", spans=[])])
            if nat.reason.startswith("no C compiler"):
                print(f"note: {nat.reason}; running on the slower bootstrap path.", file=sys.stderr)
            elif args.verbose and nat.reason != "the program has errors":
                print(f"[exc] bootstrap path (temporary, D-055): {nat.reason}", file=sys.stderr)
    elif args.verbose:
        print("[exc] bootstrap path (--backend=python)", file=sys.stderr)
    return run_file(args.file, capture_stdout=False)


def main(argv: list[str] | None = None) -> int:
    _ensure_utf8_streams()
    argv = list(sys.argv[1:] if argv is None else argv)
    commands = {"run", "build", "check", "explain", "hw", "tune"}
    if argv and argv[0] not in commands and argv[0] not in ("-h", "--help", "--version") \
            and any(a.endswith(SOURCE_EXTENSIONS) and not a.startswith("-") for a in argv):
        argv = ["run", *argv]
    gcc: dict = {"level": None, "extra": [], "verbose": False, "jobs": None}
    if argv and argv[0] in ("run", "build"):
        rest, gcc = split_gcc_flags(argv[1:])
        argv = [argv[0], *rest]
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.cmd in ("run", "build"):
        if gcc["level"] is not None:
            args.optimize = gcc["level"]
        args.cc_extra = gcc["extra"]
        args.jobs = gcc["jobs"]
        if gcc["verbose"]:
            args.verbose = True
        if args.optimize in ("Ofast",):
            print("note: -Ofast allows fast-math: Float results may differ in the last digits from -O2 "
                  "(and from the bootstrap path). Use -O3 for identical results.", file=sys.stderr)

    if args.cmd is None:
        ap.print_help()
        return 0

    if args.cmd == "run":
        from excession.compiler import run_file

        if sys.stderr.isatty() and sys.stdin.isatty():  # the tip is interactive-only
            _maybe_tune_hint()
        if args.output:  # gcc meaning of -o: write the program, do not run it
            from excession.native import build

            code, msg = build(args.file, args.output, args.optimize, args.cc_extra)
            print(msg, file=sys.stderr if code else sys.stdout)
            return code
        res = _run_cli(args)
        if not res.ok:
            print(res.render_errors(args.format), file=sys.stderr)
            return 1
        return 0

    if args.cmd == "build":
        from excession.native import build

        code, msg = build(args.file, args.output, args.optimize, args.cc_extra)
        print(msg, file=sys.stderr if code else sys.stdout)
        return code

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

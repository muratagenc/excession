#!/usr/bin/env python3
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""perf-1 benchmark runner (D-050): excession vs CPython reference, paired process runs, 95% bootstrap CI.

Usage: python3 tools/bench.py --vs-c [--runs 7]   (native-1: Excession native vs C, tools/bench_vs_c.py)
       python3 tools/bench.py [--quick] [--runs N] [--only b2_spectral] [--no-save] [--excession-root DIR] [--label L]
`--excession-root` runs the excession package of another checkout (e.g. a `git worktree` of 0.1.0) for before/after rows.
Each run is a fresh process (Kalibera-Jones: process-level repetition), order alternates per pair.
Raw data goes to bench/results/<date>-<host>.json with Python version and machine profile.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import tempfile
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from excession import __version__  # noqa: E402
from excession.benchstats import geomean, ratio_ci, summarize  # noqa: E402

BENCH = ROOT / "bench"


ENV = dict(os.environ)


def _time(cmd: list[str], cwd: Path = ROOT) -> tuple[float, str]:
    t0 = time.perf_counter()
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, check=True, env=ENV).stdout
    return time.perf_counter() - t0, out


def _commit(root: Path) -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              cwd=root, check=True).stdout.strip() + ("" if not _dirty(root) else "+dirty")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _dirty(root: Path) -> bool:
    return bool(subprocess.run(["git", "status", "--porcelain", "--", "excession"], capture_output=True, text=True,
                               cwd=root).stdout.strip())


def run(names: list[str], runs: int, groot: Path = ROOT) -> dict:
    rows = []
    for name in names:
        g_cmd = [sys.executable, "-m", "excession", "run", str(BENCH / f"{name}.exc")]
        p_cmd = [sys.executable, str(BENCH / f"{name}.py")]
        _, g_out = _time(g_cmd, groot)  # warm-up pair (disk cache), discarded
        _, p_out = _time(p_cmd)
        if g_out != p_out:
            raise SystemExit(f"{name}: excession output {g_out!r} != CPython output {p_out!r}")
        g, p = [], []
        for i in range(runs):
            pair = [(g, g_cmd, groot), (p, p_cmd, ROOT)] if i % 2 == 0 else [(p, p_cmd, ROOT), (g, g_cmd, groot)]
            for sink, cmd, cwd in pair:
                sink.append(_time(cmd, cwd)[0])
        r, lo, hi = ratio_ci(g, p)
        rows.append({"bench": name, "excession_s": g, "cpython_s": p, "ratio": r, "ratio_ci95": [lo, hi],
                     "excession": summarize(g), "cpython": summarize(p), "output": g_out.strip()})
    return {
        "date": dt.datetime.now().isoformat(timespec="seconds"), "excession_version": __version__,
        "excession_root": "this checkout" if groot == ROOT else f"other checkout ({groot.name})", "excession_commit": _commit(groot),
        "python": sys.version, "machine": platform.platform(), "cpu": platform.processor() or platform.machine(),
        "runs": runs, "rows": rows,
        "geomean_ratio": geomean(b) if (b := [r["ratio"] for r in rows if r["bench"].startswith("b")]) else None,
        "cache": ENV.get("EXCESSION_CACHE", "on"),
        "note": "wall time per fresh process, includes excession compile unless cache=warm; ratio = excession / CPython;"
                " geomean over B-tasks (b*) only",
    }


def gen_l3(lines: int) -> str:
    """Deterministic excession program of about `lines` lines (functions, records, loops, ifs) for L3."""
    out = ["# L3 generated program", "record Pt", "    x: Int", "    y: Float"]
    k = 0
    while len(out) < lines - 2:
        out += [f"fn f{k}(a: Int, b: Float) -> Float", f"    var s = b * {k}.5", "    var i = 0",
                "    while i < a", "        if i mod 3 == 0", f"            s = s + 1.0 / (b + {k + 1}.0)",
                "        else", "            s = s - 0.25", "        i = i + 1",
                f"    let p = Pt(x: a + {k}, y: s)", "    return p.y + 2.0 * s", ""]
        k += 1
    out.append(f"print f{k - 1}(3, 1.5)")
    return "\n".join(out) + "\n"


def run_l3(sizes: list[int], runs: int, groot: Path = ROOT) -> list[dict]:
    """L3 cold compile latency: `exc check` in a fresh process, cache off (check never uses the cache)."""
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for size in sizes:
            f = Path(td) / f"l3_{size}.exc"
            f.write_text(gen_l3(size))
            cmd = [sys.executable, "-m", "excession", "check", str(f)]
            _time(cmd, groot)  # warm-up (disk cache), discarded
            ts = [_time(cmd, groot)[0] for _ in range(runs)]
            rows.append({"bench": f"l3_check_{size}_lines", "lines": len(f.read_text().splitlines()),
                         "seconds": ts, "summary": summarize(ts)})
    return rows


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--vs-c" in argv:  # native-1 (D-055): Excession native vs C, see tools/bench_vs_c.py
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from bench_vs_c import main as vs_c_main

        return vs_c_main([x for x in argv if x != "--vs-c"])
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true", help="3 runs, for CI; no claims from it")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--only", action="append")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--excession-root", type=Path, default=ROOT, help="checkout whose excession package is timed")
    ap.add_argument("--label", default="", help="suffix for the results file name")
    ap.add_argument("--cache", choices=("off", "warm"), default="off",
                    help="off: every run compiles (default, comparable with 0.1.0); warm: compile cache reused")
    ap.add_argument("--l3", action="store_true", help="also time cold `exc check` of 1 000 / 5 000 lines")
    a = ap.parse_args(argv)
    ENV["EXCESSION_CACHE"] = "off" if a.cache == "off" else "on"
    names = a.only or sorted(p.stem for p in BENCH.glob("*.exc"))
    res = run(names, 3 if a.quick else a.runs, a.excession_root.resolve())
    if a.l3:
        res["l3"] = run_l3([1000, 5000], 3 if a.quick else a.runs, a.excession_root.resolve())
        for row in res["l3"]:
            sm = row["summary"]
            print(f"{row['bench']:<22} {sm['mean']:.3f}s  95% CI [{sm['ci_lo']:.3f}, {sm['ci_hi']:.3f}]  n={sm['n']}")
    for row in res["rows"]:
        lo, hi = row["ratio_ci95"]
        print(f"{row['bench']:<14} excession {row['excession']['median']:.3f}s  cpython {row['cpython']['median']:.3f}s"
              f"  ratio {row['ratio']:.2f}x  95% CI [{lo:.2f}, {hi:.2f}]  n={res['runs']}")
    if res["geomean_ratio"] is not None:
        print(f"geomean ratio (B-tasks) {res['geomean_ratio']:.2f}x")
    if not a.no_save and not a.quick:
        tag = f"-{a.label}" if a.label else ""
        out = BENCH / "results" / f"{res['date'][:10]}-{__version__}{tag}-cache-{a.cache}-full.json"
        out.write_text(json.dumps(res, indent=1) + "\n")
        print(f"raw data: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# Copyright 2026 Murat A. Genc. Apache-2.0.
"""perf-1 benchmark runner (D-050): gencai vs CPython reference, paired process runs, 95% bootstrap CI.

Usage: python3 tools/bench.py [--quick] [--runs N] [--only b2_spectral] [--no-save]
Each run is a fresh process (Kalibera-Jones: process-level repetition), order alternates per pair.
Raw data goes to bench/results/<date>-<host>.json with Python version and machine profile.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from gencai import __version__  # noqa: E402
from gencai.benchstats import geomean, ratio_ci, summarize  # noqa: E402

BENCH = ROOT / "bench"


def _time(cmd: list[str]) -> tuple[float, str]:
    t0 = time.perf_counter()
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, check=True).stdout
    return time.perf_counter() - t0, out


def run(names: list[str], runs: int) -> dict:
    rows = []
    for name in names:
        g_cmd = [sys.executable, "-m", "gencai", "run", str(BENCH / f"{name}.gai")]
        p_cmd = [sys.executable, str(BENCH / f"{name}.py")]
        _, g_out = _time(g_cmd)  # warm-up pair (disk cache), discarded
        _, p_out = _time(p_cmd)
        if g_out != p_out:
            raise SystemExit(f"{name}: gencai output {g_out!r} != CPython output {p_out!r}")
        g, p = [], []
        for i in range(runs):
            pair = [(g, g_cmd), (p, p_cmd)] if i % 2 == 0 else [(p, p_cmd), (g, g_cmd)]
            for sink, cmd in pair:
                sink.append(_time(cmd)[0])
        r, lo, hi = ratio_ci(g, p)
        rows.append({"bench": name, "gencai_s": g, "cpython_s": p, "ratio": r, "ratio_ci95": [lo, hi],
                     "gencai": summarize(g), "cpython": summarize(p), "output": g_out.strip()})
    return {
        "date": dt.datetime.now().isoformat(timespec="seconds"), "gencai_version": __version__,
        "python": sys.version, "machine": platform.platform(), "cpu": platform.processor() or platform.machine(),
        "runs": runs, "rows": rows,
        "geomean_ratio": geomean([row["ratio"] for row in rows]) if rows else None,
        "note": "wall time per fresh process, includes gencai compile; ratio = gencai / CPython",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true", help="3 runs, for CI; no claims from it")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--only", action="append")
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args(argv)
    names = a.only or sorted(p.stem for p in BENCH.glob("*.gai"))
    res = run(names, 3 if a.quick else a.runs)
    for row in res["rows"]:
        lo, hi = row["ratio_ci95"]
        print(f"{row['bench']:<14} gencai {row['gencai']['median']:.3f}s  cpython {row['cpython']['median']:.3f}s"
              f"  ratio {row['ratio']:.2f}x  95% CI [{lo:.2f}, {hi:.2f}]  n={res['runs']}")
    print(f"geomean ratio {res['geomean_ratio']:.2f}x")
    if not a.no_save and not a.quick:
        out = BENCH / "results" / f"{res['date'][:10]}-{__version__}-{'quick' if a.quick else 'full'}.json"
        out.write_text(json.dumps(res, indent=1) + "\n")
        print(f"raw data: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

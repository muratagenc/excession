#!/usr/bin/env python3
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Speed gate, first version (native-1, D-055; owner rule "always faster than C").

Compares a fresh `tools/bench.py --vs-c` result with the committed baseline (bench/baseline-vs-c.json).
It gates on Excession/C time RATIOS measured in the same job (paired, so a slower CI machine does not fail it),
using the bootstrap CI so noise alone does not fail it:
  1. regression: a row fails when its ratio's 95% CI LOWER bound is more than 10% above the baseline ratio;
  2. lost win:   a row the baseline won (CI upper < 1, "faster than C") fails when its CI UPPER bound is >= 1
                 (native-2b, D-059: a win must stay a measured win; a drift to [0.99, 1.01] is a loss).
A failure blocks the merge unless Murat approves (owner decision 2026-12-14).
Other machine (CPU model differs from the baseline's, e.g. a CI runner): Excession/C ratios move a little between
CPUs, so the gate uses 1.25 for rule 1, and rule 2 checks EVERY win but fails only on a clear loss there
(CI lower >= 1); before D-059 it checked only wins with CI upper <= 0.8, which left B4's 0.975 unprotected.
Control rows ("control": true) are gated on the baseline's machine only (2026-12-25).
Switch rule: when a baseline measured on the runner class is committed, that one is used at full strictness.
Usage: python3 tools/speed_gate.py BASELINE.json CURRENT.json   (exit 0 pass, 1 fail)
       python3 tools/speed_gate.py --make-baseline RESULT.json > bench/baseline-vs-c.json
"""
from __future__ import annotations

import json
import sys

THRESHOLD = 1.10


def ratios(res: dict) -> dict[str, dict]:
    out = {}
    for row in res["rows"]:
        for k, v in row["ratios"].items():
            out[f"{row['task']}:{k}"] = v
    return out


def gate(baseline: dict, current: dict, threshold: float = THRESHOLD) -> list[str]:
    base, cur = ratios(baseline), ratios(current)
    same_machine = baseline.get("machine", {}).get("cpu") == current.get("machine", {}).get("cpu")
    if not same_machine:
        threshold = max(threshold, 1.25)
    problems = []
    for key, b in base.items():
        c = cur.get(key)
        if c is None:
            problems.append(f"{key}: missing from the current run")
            continue
        lo = c["ci95"][0]
        # Control rows (fast-math, restrict, hand-vectorized C...) measure how fast the OTHER C build is on this CPU;
        # on a different CPU their own vectorization changes (2026-12-25: GitHub's runner ran B2 fast-math C 8x
        # faster than C -O2), so they only gate on the baseline's machine. Excession regressions still show in every
        # non-control row of the same run.
        if (b.get("control") or c.get("control")) and not same_machine:
            continue
        if lo > b["ratio"] * threshold:
            problems.append(f"{key}: regression {b['ratio']:.3f}x -> {c['ratio']:.3f}x (CI low {lo:.3f} > "
                            f"{threshold:.2f} x baseline)")
        hi = c["ci95"][1]
        bound, edge = (hi, "high") if same_machine else (lo, "low")
        if b.get("faster_than_c") and bound >= 1.0:
            problems.append(f"{key}: lost a 'faster than C' row ({b['ratio']:.3f}x -> {c['ratio']:.3f}x, "
                            f"CI {edge} {bound:.3f} >= 1)")
    return problems


def make_baseline(res: dict) -> dict:
    keep = ("date", "excession", "runs", "cc", "exc_flags", "c_flags", "machine")
    return {**{k: res[k] for k in keep if k in res},
            "rows": [{"task": r["task"], "ratios": r["ratios"]} for r in res["rows"]]}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) == 2 and argv[0] == "--make-baseline":
        print(json.dumps(make_baseline(json.loads(open(argv[1], encoding="utf-8").read())), indent=1))
        return 0
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    base = json.loads(open(argv[0], encoding="utf-8").read())
    cur = json.loads(open(argv[1], encoding="utf-8").read())
    problems = gate(base, cur)
    for p in problems:
        print("SPEED GATE FAIL " + p)
    if not problems:
        print(f"speed gate: pass ({len(ratios(base))} rows vs baseline {base.get('date', '?')})")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

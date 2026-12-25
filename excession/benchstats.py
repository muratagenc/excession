# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Benchmark statistics, stdlib only (perf-1, D-050).

Protocol after Kalibera & Jones, "Rigorous Benchmarking in Reasonable Time", ISMM 2013,
doi:10.1145/2464157.2464160: repeat at the process level, not only in-process.
Geomean of ratios and the percentile bootstrap are standard statistics, not from that paper.
Rule 2: generic, copy candidate for sharedlib (copied, never imported).
"""
from __future__ import annotations

import math
import random
import statistics

__all__ = ["geomean", "bootstrap_ci", "ratio_ci", "summarize"]


def geomean(xs: list[float]) -> float:
    if not xs or any(x <= 0 for x in xs):
        raise ValueError("geomean needs positive values")
    return math.exp(statistics.fmean(math.log(x) for x in xs))


def bootstrap_ci(xs: list[float], stat=statistics.fmean, *, n: int = 10_000,
                 level: float = 0.95, seed: int = 0) -> tuple[float, float]:
    """Percentile bootstrap CI of `stat` over `xs` (fixed seed: reproducible)."""
    if len(xs) < 2:
        return (xs[0], xs[0]) if xs else (math.nan, math.nan)
    rng = random.Random(seed)
    k = len(xs)
    reps = sorted(stat([xs[rng.randrange(k)] for _ in range(k)]) for _ in range(n))
    lo = reps[int((1 - level) / 2 * n)]
    hi = reps[min(n - 1, int((1 + level) / 2 * n))]
    return lo, hi


def ratio_ci(a: list[float], b: list[float], **kw) -> tuple[float, float, float]:
    """Paired per-process ratios a[i]/b[i] (alternating runs cancel drift): geomean and bootstrap CI."""
    if len(a) != len(b):
        raise ValueError("paired samples must have equal length")
    logs = [math.log(x / y) for x, y in zip(a, b)]
    lo, hi = bootstrap_ci(logs, **kw)
    return math.exp(statistics.fmean(logs)), math.exp(lo), math.exp(hi)


def summarize(xs: list[float], **kw) -> dict[str, float]:
    lo, hi = bootstrap_ci(xs, **kw)
    return {"n": len(xs), "mean": statistics.fmean(xs), "median": statistics.median(xs),
            "ci_lo": lo, "ci_hi": hi}

#!/usr/bin/env python3
# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""native-1 (D-055): Excession native vs C on B1-B4 (`python3 tools/bench.py --vs-c`).

Rules (D-055): same algorithm (bench/c/*.c), same machine, scaled inputs so a C run takes ~0.1-2 s, outputs
checked BEFORE timing (ints exact; Excession floats exact, C floats |rel| <= 1e-9 since GNU-mode C may contract to FMA),
process-level repetition with interleaved, rotating order, median + paired bootstrap CI of the ratio
(benchstats; Kalibera & Jones, ISMM 2013, doi:10.1145/2464157.2464160).
"Faster than C" is claimed only for a row whose 95% CI upper bound is < 1. Single-thread rows only: native-1 has
no parallel loops yet (all-core rows come with native-2).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from excession import __version__, native  # noqa: E402
from excession.benchstats import ratio_ci, summarize  # noqa: E402

# task -> (exc file, regex replacement scaling the size, C argv for the same size)
TASKS = {
    "b1_nbody": ("b1_nbody.exc", (r"while step < 20000", "while step < 5000000"), ["5000000"]),
    "b2_spectral": ("b2_spectral.exc", (r"(?m)^let n = 100$", "let n = 2000"), ["2000"]),
    "b3_binary_trees": ("b3_binary_trees.exc", (r"(?m)^let max_depth = 12$", "let max_depth = 18"), ["18"]),
    "b4_fannkuch": ("b4_fannkuch.exc", (r"(?m)^let n = 9$", "let n = 10"), ["10"]),
}
C_BUILDS = {  # how a C programmer builds it: gcc's default (GNU) dialect
    "c_O2": ["-O2"],
    "c_O3_native": ["-O3", "-march=native"],
    # control: the same optimizer flags as `exc -O max` (minus -ffp-contract=off), so a win cannot be just flags
    "c_O3_native_maxflags": ["-O3", "-march=native", "-fno-math-errno", "-funroll-loops"],
    # control (claude-code-2, native-1 close-out): the fastest legal-in-C float build. Its output is NOT identical
    # (reassociation), so it is verified with a looser tolerance and never counts as a won or lost row.
    "c_O3_native_fastmath": ["-O3", "-march=native", "-ffast-math"],
}
# Extra per-task control builds (name suffix, extra flags): the pool allocator the fastest B3 C entries use, and
# B4 with 32-bit elements (the pre-close-out reference; Excession Int is 64-bit, reports/native-1-b4.md).
# native-3b (D-062): B2 with C99 `restrict` (haiku: is "no aliasing" alone the win?).
TASK_CONTROLS = {"b3_binary_trees": [("_pool", ["-DPOOL"])], "b4_fannkuch": [("_int32", ["-DINT32"])],
                 "b2_spectral": [("_restrict", ["-DRESTRICT"])]}
# Hand-optimized C controls (other source file, exact flags): D-062 section 3, the row-blocked B2 written by hand with
# the same x86-64-v3 clone Excession emits. Published next to the claim, never the claim baseline.
HAND_CONTROLS = {"b2_spectral": [("c_O2_handrows", "b2_spectral_rows.c",
                                  ["-O2", "-ffp-contract=off",
                                   '-DATTR=__attribute__((target_clones("arch=x86-64-v3","default")))'])]}
FASTMATH_TOL = 1e-6  # relative; reassociated sums drift further than FMA contraction


def is_control(name: str) -> bool:
    """Control rows are published for context; they are never a "faster than C" claim and never gate a lost win."""
    return name.endswith(("_pool", "_int32", "_restrict", "_handrows")) or "fastmath" in name


def _nums(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?", text)


def exact_float_for(build: str) -> bool:
    """Excession builds must print identical floats (D-055); C builds may contract to FMA (GNU default)."""
    return not build.startswith("c_")


def same_output(a: str, b: str, exact_float: bool, tol: float = 1e-9) -> bool:
    na, nb = _nums(a), _nums(b)
    if len(na) != len(nb):
        return False
    for x, y in zip(na, nb):
        if "." in x or "e" in x or "." in y or "e" in y:
            fx, fy = float(x), float(y)
            if exact_float and fx != fy:
                return False
            if abs(fx - fy) > tol * max(abs(fx), abs(fy), 1e-300):
                return False
        elif x != y:
            return False
    return True


def build_all(td: Path, cc: str, tasks: list[str]) -> dict[str, dict[str, list[str]]]:
    cmds: dict[str, dict[str, list[str]]] = {}
    for task in tasks:
        exc_file, (pat, rep), cargs = TASKS[task]
        src = (ROOT / "bench" / exc_file).read_text(encoding="utf-8")
        scaled, n = re.subn(pat, rep, src)
        if n != 1:
            raise SystemExit(f"{task}: could not scale the input (pattern {pat!r})")
        sfile = td / exc_file
        sfile.write_text(scaled, encoding="utf-8")
        cmds[task] = {}
        for level in ("default", "max"):
            out = td / f"{task}-exc-{level}{native.exe_suffix()}"
            code, msg = native.build(str(sfile), str(out), level)
            if code != 0:
                raise SystemExit(f"{task}: exc build failed: {msg}")
            cmds[task][f"exc_{level}"] = [str(out)]
        variants = dict(C_BUILDS)
        csrc = ROOT / "bench" / "c" / f"{task}.c"
        for name, flags in variants.items():
            out = td / f"{task}-{name}{native.exe_suffix()}"
            subprocess.run([cc, *flags, str(csrc), "-o", str(out), "-lm"], check=True)
            cmds[task][name] = [str(out), *cargs]
        for suffix, extra in TASK_CONTROLS.get(task, []):
            for name, flags in list(variants.items())[:2]:
                out = td / f"{task}-{name}{suffix}{native.exe_suffix()}"
                subprocess.run([cc, *flags, *extra, str(csrc), "-o", str(out), "-lm"], check=True)
                cmds[task][f"{name}{suffix}"] = [str(out), *cargs]
        for name, fname, flags in HAND_CONTROLS.get(task, []):
            out = td / f"{task}-{name}{native.exe_suffix()}"
            subprocess.run([cc, *flags, str(ROOT / "bench" / "c" / fname), "-o", str(out), "-lm"], check=True)
            cmds[task][name] = [str(out), *cargs]
    return cmds


def _run(cmd: list[str]) -> tuple[float, str]:
    t0 = time.perf_counter()
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    return time.perf_counter() - t0, out


def measure(cmds: dict[str, dict[str, list[str]]], runs: int) -> list[dict]:
    rows = []
    for task, variants in cmds.items():
        names = list(variants)
        outs = {n: _run(variants[n])[1] for n in names}  # warm-up + verification, not timed
        ref = outs["exc_default"]
        verified = {}
        for n in names:
            # Excession builds must match exactly (D-055). Any C build may contract to FMA in GNU mode: gcc's
            # default is -ffp-contract=fast, and a toolchain whose default -march has FMA contracts even at -O2
            # (GitHub ubuntu runner, 2026-12-25: c_O2 B1 differed in the 13th digit). C rows: |rel| <= 1e-9.
            exact = exact_float_for(n)
            tol = FASTMATH_TOL if "fastmath" in n else 1e-9
            verified[n] = same_output(ref, outs[n], exact_float=exact, tol=tol)
            if not verified[n]:
                raise SystemExit(f"{task}: output of {n} differs from Excession -- not timed:\n{outs[n]}\nvs\n{ref}")
        times: dict[str, list[float]] = {n: [] for n in names}
        for r in range(runs):
            order = names[r % len(names):] + names[:r % len(names)]  # rotate: no variant always first
            for n in order:
                times[n].append(_run(variants[n])[0])
        row = {"task": task, "verified": verified, "seconds": times,
               "summary": {n: summarize(ts) for n, ts in times.items()}, "ratios": {}}
        for e in ("exc_default", "exc_max"):
            for c in [n for n in names if n.startswith("c_")]:
                g, lo, hi = ratio_ci(times[e], times[c])
                ctl = is_control(c)
                row["ratios"][f"{e}/{c}"] = {"ratio": g, "ci95": [lo, hi], "faster_than_c": hi < 1.0 and not ctl,
                                             **({"control": True} if ctl else {})}
        rows.append(row)
    return rows


def machine() -> dict:
    cpu = platform.processor() or platform.machine()
    try:
        for ln in Path("/proc/cpuinfo").read_text().splitlines():
            if ln.startswith("model name"):
                cpu = ln.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    gov = ""
    try:
        gov = Path("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read_text().strip()
    except OSError:
        pass
    return {"cpu": cpu, "cores": os.cpu_count(), "os": platform.platform(), "python": platform.python_version(),
            "cpu_governor": gov}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--only", action="append", choices=sorted(TASKS))
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    cc = native.find_cc()
    if cc is None:
        print("no C compiler found; --vs-c needs one", file=sys.stderr)
        return 1
    ccv = subprocess.run([cc, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    tasks = a.only or list(TASKS)
    td = Path(tempfile.mkdtemp(prefix="exc-vs-c-"))
    try:
        rows = measure(build_all(td, cc, tasks), a.runs)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    res = {"date": dt.datetime.now().isoformat(timespec="seconds"), "excession": __version__, "runs": a.runs,
           "cc": ccv, "exc_flags": {lv: native.cc_flags(lv) for lv in ("default", "max")}, "c_flags": C_BUILDS,
           "machine": machine(), "single_thread": True, "rows": rows}
    for row in rows:
        sm = row["summary"]
        print(f"{row['task']}: " + "  ".join(f"{n} {sm[n]['median']:.3f}s" for n in sm))
        for k, v in row["ratios"].items():
            lo, hi = v["ci95"]
            mark = "  FASTER THAN C" if v["faster_than_c"] else ("  (control)" if v.get("control") else "")
            print(f"   {k:<34} {v['ratio']:.3f}x  95% CI [{lo:.3f}, {hi:.3f}]{mark}")
    if not a.no_save:
        out = a.out or ROOT / "bench" / "results" / f"{res['date'][:10]}-native1-vs-c.json"
        out.write_text(json.dumps(res, indent=1) + "\n")
        print(f"raw data: {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

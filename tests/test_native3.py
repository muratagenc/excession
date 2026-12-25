# Copyright 2026 Murat A. Genc. Apache-2.0.
"""native-3 (D-060, D-061): loop split + runtime CPU dispatch.

A nest of the restricted D-060 form computes its pure float prefix for all iterations first (a vectorisable pass in a
hot function with an AVX2 clone), then runs the rest in the original order. Required tests (D-060 section 5):
output identical at every level and with the split forced off / forced to the portable fallback, no fast-math
anywhere, and negative tests where the transform must NOT fire."""
from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from excession import native
from excession.compiler import run_source

ROOT = Path(__file__).resolve().parents[1]
CC = native.find_cc()
_TMP = tempfile.mkdtemp(prefix="exc-native3-test-")
_OLD: dict[str, str | None] = {}


def setUpModule() -> None:
    for k, v in (("XDG_CACHE_HOME", _TMP), ("EXCESSION_CACHE", "on")):
        _OLD[k] = os.environ.get(k)
        os.environ[k] = v


def tearDownModule() -> None:
    for k, v in _OLD.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(_TMP, ignore_errors=True)


def gen(src: str, name: str = "t.exc") -> str:
    c, why = native.generate(src, name)
    assert c is not None, why
    return c


# A small n-body-like nest in the D-060 form. {EXTRA} is one more statement in the inner body (negative tests).
NEST = '''use python "math"
record P
    x: Float
    y: Float
    v: Float
    m: Float

fn twice(a: Float) -> Float
    return a + a

var ps: List[P] = [P(x: 0.0, y: 0.0, v: 0.0, m: 1.0), P(x: 1.0, y: 2.0, v: 0.0, m: 2.0), P(x: -3.0, y: 0.5, v: 0.0, m: 3.0), P(x: {X3}, y: {Y3}, v: 0.0, m: 0.5)]
var dt = 0.01
var acc = 0.0
let n = ps.length()
print "start"
var step = 0
while step < {STEPS}
    var i = 0
    while i < n
        var j = {JINIT}
        while j < n
            let dx = ps[i].x - ps[j].x
            let dy = ps[i].y - ps[j].y
            let d2 = dx * dx + dy * dy
            let r: Float = math.sqrt(d2)
            let f = dt / (d2 * r)
            ps[i].v = ps[i].v - dx * f * ps[j].m
            ps[j].v = ps[j].v + dx * f * ps[i].m
            acc = acc + f
{EXTRA}
            j = j + 1
        i = i + 1
    var k = 0
    while k < n
        ps[k].x = ps[k].x + dt * ps[k].v
        k = k + 1
    step = step + 1
print acc
print ps[0].x
print ps[3].v
'''


def nest(extra: str = "", steps: int = 40, x3: str = "4.0", y3: str = "-1.0", jinit: str = "i + 1") -> str:
    return NEST.format(EXTRA=("            " + extra) if extra else "", STEPS=steps, X3=x3, Y3=y3, JINIT=jinit)


NEGATIVE = {  # the transform must not fire: each one can change what the prefix reads, or has an effect
    "prefix_field_written": "ps[j].x = ps[j].x + 0.0",
    "invariant_assigned": "dt = dt * 1.0",
    "print_in_nest": "print dx",
    "user_call_in_nest": "acc = acc + twice(0.0)",
    "list_append_in_nest": "ps.append(P(x: 9.0, y: 9.0, v: 0.0, m: 1.0))",
    "element_replaced": "ps[j] = ps[i]",
    "loop_var_assigned": "i = i + 0",
}


@unittest.skipIf(CC is None, "no C compiler on this machine")
class LoopSplitTests(unittest.TestCase):
    def run_both(self, src: str, name: str, level: str = "default"):
        py = run_source(src, name, capture_stdout=True)
        nat = native.prepare(src, name, level)
        self.assertIsNotNone(nat.exe, nat.reason)
        nr = native.run_native(nat.exe, src, name, capture=True)
        return py, nr

    def compile_run(self, csrc: str, level: str, extra: list[str]) -> subprocess.CompletedProcess:
        out = Path(_TMP) / f"v{abs(hash((csrc, level, tuple(extra))))}{native.exe_suffix()}"
        ok, msg = native.compile_c(csrc, str(out), CC, level, extra)
        self.assertTrue(ok, msg)
        return subprocess.run([str(out)], capture_output=True, text=True)

    def test_b1_nest_is_split_and_original_kept(self) -> None:
        c = gen((ROOT / "bench/b1_nbody.exc").read_text(encoding="utf-8"), "bench/b1_nbody.exc")
        self.assertIn("XHOT static int xnest0(", c)
        self.assertIn("if (xnest0(", c)
        self.assertEqual(c.count("XHOT static int xnest"), 1, "only the step nest qualifies (energy() does not)")
        self.assertIn('target_clones("arch=x86-64-v3", "default")', c)
        # the original loop is still emitted (XSPLIT off, or more than XSPLIT_MAX iterations)
        self.assertIn("xsqrt(", c.split("int main(void)")[1])

    def test_split_variants_byte_identical(self) -> None:
        """Dispatched clone, portable fallback (no clone), split off, split capped below the nest size, and every
        level: all print exactly what the bootstrap path prints."""
        progs = {"b1_nbody": (ROOT / "bench/b1_nbody.exc").read_text(encoding="utf-8"),
                 "nest": nest(), "nest_skip": nest(jinit="i + 2", x3="4.5")}
        builds = [("default", []), ("default", ["-DXNO_SPLIT"]), ("default", ["-DXSPLIT_BASELINE"]),
                  ("default", ["-DXSPLIT_MAX=3"]), ("max", []), ("debug", []), ("O3", []), ("O1", [])]
        for name, src in progs.items():
            py = run_source(src, f"{name}.exc", capture_stdout=True)
            self.assertTrue(py.ok, name)
            csrc = gen(src, f"{name}.exc")
            self.assertIn("xnest0", csrc, name)
            for level, extra in builds:
                with self.subTest(prog=name, level=level, extra=extra):
                    r = self.compile_run(csrc, level, extra)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertEqual(r.stdout, py.stdout)

    def test_split_is_on_where_measured(self) -> None:
        """gcc >= 11 on x86-64 Linux, optimized: the split path is compiled in (else the test documents why not)."""
        with tempfile.TemporaryDirectory() as td:
            cfile = Path(td) / "p.c"
            cfile.write_text(gen(nest()), encoding="utf-8")
            macros = subprocess.run([CC, *native.cc_flags("default"), "-E", "-dM", str(cfile)],
                                    capture_output=True, text=True).stdout
        m = re.search(r"#define __GNUC__ (\d+)", macros)
        gcc_ok = m is not None and int(m.group(1)) >= 11 and "__clang__" not in macros
        on = "#define XSPLIT 1" in macros
        if gcc_ok and platform.system() == "Linux" and platform.machine() in ("x86_64", "AMD64"):
            self.assertTrue(on)
        else:
            self.assertFalse(on, "D-061: the split is on only where it was measured")

    def test_negative_cases_do_not_split_and_stay_identical(self) -> None:
        for name, extra in NEGATIVE.items():
            with self.subTest(case=name):
                src = nest(extra, steps=3)
                csrc, why = native.generate(src, f"{name}.exc")
                if csrc is not None:
                    self.assertNotIn("xnest", csrc)
                py, nr = self.run_both(src, f"{name}.exc")
                self.assertEqual(nr.stdout, py.stdout)
                self.assertEqual(nr.ok, py.ok)

    def test_no_heavy_op_no_split(self) -> None:
        src = nest().replace("let r: Float = math.sqrt(d2)", "let r = d2 + 1.0").replace(
            "let f = dt / (d2 * r)", "let f = dt * (d2 * r)")
        self.assertNotIn("xnest", gen(src))

    def test_failures_inside_the_vector_pass_match_the_bootstrap_path(self) -> None:
        """Two particles at the same place: d2 = 0, so `dt / (d2 * r)` divides by zero (E031) inside pass B."""
        same = nest(x3="1.0", y3="2.0", steps=3)
        neg = nest(steps=3).replace("let r: Float = math.sqrt(d2)", "let r: Float = math.sqrt(dx)")
        for name, src in (("zero_div", same), ("sqrt_negative", neg)):
            with self.subTest(case=name):
                self.assertIn("xnest0", gen(src))
                py, nr = self.run_both(src, f"{name}.exc")
                self.assertFalse(py.ok)
                self.assertEqual(nr.ok, py.ok)
                self.assertEqual(nr.stdout, py.stdout)
                self.assertEqual([d.code for d in nr.diagnostics], [d.code for d in py.diagnostics])

    def test_assigned_outer_variable_is_copied_back(self) -> None:
        src = nest()
        self.assertIn("*p_v_acc = v_acc;", gen(src))
        py, nr = self.run_both(src, "acc.exc")
        self.assertTrue(py.ok)
        self.assertEqual(nr.stdout, py.stdout)

    def test_no_fast_math_anywhere(self) -> None:
        c = gen((ROOT / "bench/b1_nbody.exc").read_text(encoding="utf-8"))
        attrs = re.findall(r"optimize\(([^)]*)\)", c)
        self.assertTrue(attrs)
        for a in attrs:
            self.assertIn('"fp-contract=off"', a)
            for bad in ("fast", "Ofast", "unsafe", "associative", "finite-math"):
                self.assertNotIn(bad, a)
        for level in native.LEVELS + ("O2", "O3"):
            for bad in native.FORBIDDEN_FLAGS:
                self.assertNotIn(bad, native.cc_flags(level))


if __name__ == "__main__":
    unittest.main()

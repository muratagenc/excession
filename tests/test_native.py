# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""native-1 (D-055): the native back end gives byte-identical results to the bootstrap path.

Every example, benchmark and SPEC golden program that is in the native subset runs on both paths; examples and
benchmarks run at all three optimize levels. Skipped only when the machine has no C compiler."""
from __future__ import annotations

import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from excession import native
from excession.compiler import run_source

ROOT = Path(__file__).resolve().parents[1]
CC = native.find_cc()
_TMP = tempfile.mkdtemp(prefix="exc-native-test-")
_OLD_ENV: dict[str, str | None] = {}


def setUpModule() -> None:  # private cache so tests never touch the user's cache
    for k, v in (("XDG_CACHE_HOME", _TMP), ("EXCESSION_CACHE", "on")):
        _OLD_ENV[k] = os.environ.get(k)
        os.environ[k] = v


def tearDownModule() -> None:
    for k, v in _OLD_ENV.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(_TMP, ignore_errors=True)


def both(src: str, file: str, level: str = "default"):
    py = run_source(src, file, capture_stdout=True)
    nat = native.prepare(src, file, level)
    if nat.exe is None:
        return py, None, nat.reason
    nr = native.run_native(nat.exe, src, file, capture=True)
    return py, nr, ""


PROBES = {
    "divmod": "print -7 div 2\nprint -7 mod 2\nprint 7 mod -3\nprint 7 div -2\nprint -9223372036854775807 - 1\n",
    "overflow": 'print "before"\nlet a = 9223372036854775807\nprint a + 1\nprint "after"\n',
    "mul_overflow": "var f = 1\nvar i = 1\nwhile i <= 25\n    f = f * i\n    i = i + 1\nprint f\n",
    "min_div": "let m = -9223372036854775807 - 1\nprint m div -1\n",
    "zero_div": 'let z = 0\nprint "x"\nprint 7 div z\n',
    "zero_fdiv": 'let z = 0.0\nprint 1.0 / z\n',
    "math_into_int": 'fn takes(n: Int)\n    print n + 1\nuse python "math"\nlet r = math.sqrt(4.0)\nprint r\n',
    "floats": "print 0.1 + 0.2\nprint 1.0 / 3.0\nprint 25.0\nprint -0.0\nprint 100000000000000000.0\n"
              "print 0.00001\nprint 0.0001\nprint 1000000000000000.0\nprint 10000000000000000.0\n",
    "alias": "fn f(a: List[Int], b: List[Int]) -> Int\n    return a[0] + b[0]\nvar xs = [1, 2]\nvar ys = xs\n"
             "ys[0] = 9\nprint xs\nprint ys\nprint f(xs, xs)\n",
    "c_injection": 'let s = "a\\"b ??/ \\\\ {1 + 2} é %s %n"\nprint s\nlet int = 3\nlet register = int + 1\n'
                   'print register\nprint "x" + "y" == "xy"\n',
    "records": 'record P\n    x: Int\n    tags: List[Str]\nvar p = P(x: 1, tags: ["a"])\nvar q = p\n'
               'q.tags.append("b")\nprint p\nprint q\nlet ps = [p, q]\nprint ps\n',
    "index_error": "let xs = [1, 2, 3]\nprint xs[1]\nprint xs[3]\n",
    "math": 'use python "math"\nprint math.sqrt(2.0)\nprint math.floor(2.5)\nlet z: Float = math.sqrt(-1.0)\nprint z\n',
    "order": 'fn f(n: Int) -> Int\n    print "f{n}"\n    return n\nprint f(1) + f(2) * f(3)\n'
             "let ok = f(0) == 1 and f(9) == 9\nprint ok\n",
    "for": "var t = 0\nfor i in 1..5\n    t = t + i\nprint t\nfor x in [1.5, 2.5]\n    print x\n",
    # Region (arena) safety: the long-lived list must survive loop-body arena releases.
    "region": "fn mk(n: Int) -> List[Int]\n    var out: List[Int] = []\n    var i = 0\n    while i < n\n"
              "        out.append(i)\n        i = i + 1\n    return out\n"
              "let keep = mk(5)\nvar total = 0\nvar k = 0\nwhile k < 1000\n    let tmp = mk(50)\n"
              "    total = total + tmp[49]\n    k = k + 1\nprint total\nprint keep\n"
              "var grow: List[List[Int]] = []\nvar j = 0\nwhile j < 3\n    grow.append(mk(j))\n    j = j + 1\nprint grow\n",
    "perm_copy": "var a = [1, 2, 3]\nvar n = 0\nwhile n < 3\n    var b = a\n    b[0] = 99\n    n = n + 1\nprint a\n",
}


@unittest.skipIf(CC is None, "no C compiler on this machine")
class NativeDifferentialTests(unittest.TestCase):
    def assert_same(self, src: str, file: str, level: str = "default", must_be_native: bool = True) -> None:
        py, nr, why = both(src, file, level)
        if nr is None:
            if must_be_native:
                self.fail(f"{file}: not native: {why}")
            return
        self.assertEqual(nr.stdout, py.stdout, f"{file} [{level}] stdout differs")
        self.assertEqual(nr.ok, py.ok, f"{file} [{level}] ok differs")
        self.assertEqual([d.code for d in nr.diagnostics], [d.code for d in py.diagnostics])
        self.assertEqual(nr.render_errors(), py.render_errors())

    def test_examples_and_benchmarks_all_levels(self) -> None:
        files = sorted(ROOT.glob("examples/*.exc")) + sorted(ROOT.glob("bench/b*.exc"))
        native_ok = {"hello", "fizzbuzz", "interop", "b1_nbody", "b2_spectral", "b3_binary_trees", "b4_fannkuch"}
        for f in files:
            src = f.read_text(encoding="utf-8")
            for level in native.LEVELS:
                with self.subTest(file=f.name, level=level):
                    self.assert_same(src, str(f.relative_to(ROOT)), level, must_be_native=f.stem in native_ok)

    def test_probes(self) -> None:
        for name, src in PROBES.items():
            with self.subTest(probe=name):
                self.assert_same(src, f"{name}.exc")

    def test_spec_golden_pairs(self) -> None:
        text = (ROOT / "SPEC.md").read_text(encoding="utf-8")
        pat = re.compile(r"(?m)^```excession\n(.*?)^```\n^```expect\n(.*?)^```$", re.S)
        n_native = 0
        for i, m in enumerate(pat.finditer(text)):
            if "since: 0.1" not in m.group(2):
                continue
            with self.subTest(spec_pair=i + 1):
                py, nr, _why = both(m.group(1), f"spec_{i + 1}.exc")
                if nr is not None:
                    n_native += 1
                    self.assertEqual(nr.stdout, py.stdout)
                    self.assertEqual(nr.render_errors(), py.render_errors())
        self.assertGreaterEqual(n_native, 5, "too few SPEC examples are native")

    def test_money_and_other_python_modules_stay_on_bootstrap_path(self) -> None:
        for src in ('let cash = $5.00\nprint cash\n', 'use python "json"\nprint 1\n', "let d = 3 days\nprint d\n"):
            csrc, why = native.generate(src, "x.exc")
            self.assertIsNone(csrc)
            self.assertIn("not in the native subset", why)

    def test_regions_are_used_where_safe_and_only_there(self) -> None:
        from excession.cgen import CGen
        from excession.compiler import check_source

        def regions(src: str) -> int:
            ck, d = check_source(src, "r.exc")
            self.assertEqual(d, [])
            g = CGen(ck, "r.exc")
            g.program()
            return g.region_loops

        b3 = (ROOT / "bench/b3_binary_trees.exc").read_text(encoding="utf-8")
        b4 = (ROOT / "bench/b4_fannkuch.exc").read_text(encoding="utf-8")
        self.assertGreaterEqual(regions(b3), 1)
        self.assertGreaterEqual(regions(b4), 1)
        # appending to an outer list inside the loop must NOT release (the list may grow into arena memory)
        self.assertEqual(regions("var xs: List[List[Int]] = []\nvar i = 0\nwhile i < 3\n    xs.append([i])\n"
                                 "    i = i + 1\nprint xs\n"), 0)

    def test_cli_build_and_run(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / ("b4" + native.exe_suffix())
            env = dict(os.environ)
            p = subprocess.run([sys.executable, "-m", "excession", "build", "bench/b4_fannkuch.exc", "-o", str(out),
                                "-O", "max"], cwd=ROOT, capture_output=True, text=True, env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            got = subprocess.run([str(out)], capture_output=True, text=True).stdout
            py = run_source((ROOT / "bench/b4_fannkuch.exc").read_text(encoding="utf-8"), "b4.exc",
                            capture_stdout=True)
            self.assertEqual(got, py.stdout)
            r = subprocess.run([sys.executable, "-m", "excession", "examples/hello.exc", "-O3", "--verbose"],
                               cwd=ROOT, capture_output=True, text=True, env=env)
            self.assertEqual(r.stdout, "Hello from Excession 0.1!\n")
            self.assertIn("native program", r.stderr)

    def test_no_compiler_is_never_silent(self) -> None:
        env = dict(os.environ, PATH=tempfile.gettempdir(), EXC_CC="", CC="")
        r = subprocess.run([sys.executable, "-m", "excession", "examples/hello.exc"], cwd=ROOT,
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.stdout, "Hello from Excession 0.1!\n")
        self.assertIn("no C compiler", r.stderr)

    def test_float_repr_matches_python(self) -> None:
        from excession.cgen import RUNTIME_C

        harness = RUNTIME_C + r"""
int main(void) { unsigned long long u; double d; static const char *l[] = {"?"}; XLOCP = l;
  while (scanf("%llx", &u) == 1) { memcpy(&d, &u, 8); xs.len = 0; xb_float(&xs, d); xprint_line(); } return 0; }"""
        rng = random.Random(7)
        vals = [0.0, -0.0, 0.1, 0.1 + 0.2, 1e16, 1e15, 1e-5, 1e-4, 5e-324, 1.7976931348623157e308,
                float("inf"), float("-inf"), float("nan"), 123456789012345678.0, 9007199254740993.0]
        vals += [struct.unpack("<d", struct.pack("<Q", rng.getrandbits(64)))[0] for _ in range(20000)]
        vals += [round(rng.uniform(-1e6, 1e6), rng.randint(0, 9)) for _ in range(5000)]
        with tempfile.TemporaryDirectory() as td:
            c = Path(td) / "fr.c"
            c.write_text(harness, encoding="utf-8")
            exe = Path(td) / ("fr" + native.exe_suffix())
            subprocess.run([CC, *native.cc_flags("default"), str(c), "-o", str(exe), "-lm"], check=True)
            inp = "\n".join("%x" % struct.unpack("<Q", struct.pack("<d", v))[0] for v in vals)
            out = subprocess.run([str(exe)], input=inp, capture_output=True, text=True).stdout.split("\n")
        bad = [(v, o) for v, o in zip(vals, out) if o != str(v)]
        self.assertEqual(bad, [])


INT_EDGE = [0, 1, -1, 2, -2, 3, -7, 7, 10, -10, 255, 65536, 2**31 - 1, -(2**31), 2**32 + 5, 3037000499, 3037000500,
            2**62, -(2**62), 2**63 - 1]  # -(2**63) is written as `-9223372036854775807 - 1` (literal limit)
FLOAT_EDGE = ["0.0", "1.0", "0.1", "0.2", "0.3", "2.5", "1000000.0", "0.000001", "123456789.123", "3.141592653589793",
              "99999999999999999999.0", "0.000000000000000000001", "1.5", "7.0"]


def _int_lit(v: int) -> str:
    if v == -(2**63):
        return "(-9223372036854775807 - 1)"
    return f"({v})" if v < 0 else str(v)


def random_program(rng: random.Random, n_stmts: int = 30) -> str:
    """Typed random Int/Float expressions over `let`-bound values (runtime values, so gcc cannot fold them),
    with negatives and values next to the Int64 limits. Each candidate statement is first run on the bootstrap path
    and kept only if it runs cleanly, so all `n_stmts` statements are compared; one final edge statement is
    appended unfiltered, so most programs end in a runtime error (E030/E031) that both paths must report alike."""
    ints = [rng.choice(INT_EDGE) * rng.choice((1, -1)) for _ in range(6)] + [-(2**63)]
    flts = [("-" if rng.random() < 0.4 else "") + rng.choice(FLOAT_EDGE) for _ in range(5)]
    lines = [f"let i{k} = {_int_lit(v)}" for k, v in enumerate(ints)]
    lines += [f"let f{k} = {v}" for k, v in enumerate(flts)]

    def iexpr(d: int) -> str:
        if d == 0 or rng.random() < 0.3:
            return rng.choice([f"i{rng.randrange(len(ints))}", str(rng.randrange(0, 20))])
        op = rng.choice(["+", "-", "*", "div", "mod", "+", "-"])
        rhs = iexpr(d - 1)
        if op in ("div", "mod") and rhs == "0":  # a literal zero divisor is a compile-time E031, not a runtime case
            rhs = f"i{rng.randrange(len(ints))}"  # runtime zeros still come from the `let` values
        e = f"({iexpr(d - 1)} {op} {rhs})"
        return f"(-{e})" if rng.random() < 0.1 else e

    def fexpr(d: int) -> str:
        if d == 0 or rng.random() < 0.3:
            return rng.choice([f"f{rng.randrange(len(flts))}", rng.choice(FLOAT_EDGE)])
        op = rng.choice(["+", "-", "*", "/"])
        rhs = fexpr(d - 1)
        if op == "/" and rhs == "0.0":
            rhs = f"f{rng.randrange(len(flts))}"
        e = f"({fexpr(d - 1)} {op} {rhs})"
        return f"(-{e})" if rng.random() < 0.1 else e

    def stmt() -> str:
        kind = rng.random()
        if kind < 0.5:
            return f"print {iexpr(rng.randint(1, 3))}"
        if kind < 0.85:
            return f"print {fexpr(rng.randint(1, 3))}"
        return f"print {iexpr(2)} {rng.choice(['<', '<=', '==', '!='])} {iexpr(2)}"

    head = "\n".join(lines) + "\n"
    kept: list[str] = []
    for _ in range(n_stmts * 20):
        if len(kept) == n_stmts:
            break
        cand = stmt()
        if run_source(head + cand + "\n", "gen.exc", capture_stdout=True).ok:
            kept.append(cand)
    return head + "\n".join(kept + [stmt()]) + "\n"


@unittest.skipIf(CC is None, "no C compiler on this machine")
class NativeRandomExpressionTests(unittest.TestCase):
    """native-1 close-out, plan step 4 (sonnet's proposal): random typed Int/Float expressions, fixed seed and a
    fixed number of programs so CI time stays bounded (~25 compiles). Fails on the first differing program and
    prints its source, so a failure is reproducible."""

    PROGRAMS = 24

    def test_random_expressions(self) -> None:
        rng = random.Random(20261214)
        stats = {"native": 0, "errors": 0}
        for p in range(self.PROGRAMS):
            src = random_program(rng)
            with self.subTest(program=p, source=src):
                py, nr, why = both(src, f"fuzz_{p}.exc", "max" if p % 3 == 0 else "default")
                self.assertIsNotNone(nr, why)
                stats["native"] += 1
                stats["errors"] += 0 if py.ok else 1
                self.assertEqual(nr.stdout, py.stdout)
                self.assertEqual(nr.ok, py.ok)
                self.assertEqual([d.code for d in nr.diagnostics], [d.code for d in py.diagnostics])
                self.assertEqual(nr.render_errors(), py.render_errors())
        # the generator must hit both clean runs and runtime errors, or it is not testing the edges
        self.assertGreater(stats["errors"], 0, stats)
        self.assertLess(stats["errors"], self.PROGRAMS, stats)


class NativeFlagsAndCacheTests(unittest.TestCase):
    def test_no_fma_contraction_or_fast_math_at_any_level(self) -> None:
        for level in native.LEVELS:
            flags = native.cc_flags(level)
            self.assertIn("-ffp-contract=off", flags)
            self.assertIn("-std=c11", flags)  # ISO mode: gcc's GNU-mode default is -ffp-contract=fast
            for bad in native.FORBIDDEN_FLAGS:
                self.assertNotIn(bad, flags)

    def test_cache_key_covers_source_level_compiler_and_cpu(self) -> None:
        cc = sys.executable  # any existing file works as a compiler identity here
        k = native.native_key("print 1\n", "a.exc", cc, "default")
        self.assertEqual(k, native.native_key("print 1\n", "a.exc", cc, "default"))
        self.assertNotEqual(k, native.native_key("print 2\n", "a.exc", cc, "default"))
        self.assertNotEqual(k, native.native_key("print 1\n", "a.exc", cc, "max"))
        self.assertNotEqual(k, native.native_key("print 1\n", "a.exc", shutil.which("sh") or "/bin/sh", "default"))
        self.assertIn("-march=native", native.cc_flags("max"))
        self.assertNotIn("-march=native", native.cc_flags("default"))


class SpeedGateTests(unittest.TestCase):
    """The gate itself (claude-code-1): 15% slower must fail, 5% slower must pass, a lost win must fail."""

    @staticmethod
    def _res(ratio: float, lo: float, hi: float, cpu: str = "X") -> dict:
        return {"machine": {"cpu": cpu}, "rows": [{"task": "b3", "ratios": {
            "exc_max/c_O2": {"ratio": ratio, "ci95": [lo, hi], "faster_than_c": hi < 1.0}}}]}

    def test_gate(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        from speed_gate import gate

        base = self._res(0.90, 0.89, 0.91)
        self.assertEqual(gate(base, self._res(0.945, 0.94, 0.95)), [])            # 5% slower: pass
        self.assertTrue(gate(base, self._res(1.035, 1.03, 1.04)))                 # 15% slower + lost win: fail
        self.assertTrue(any("lost" in p for p in gate(self._res(0.95, 0.94, 0.96), self._res(1.02, 1.01, 1.03))))
        # another CPU: 15% is tolerated, but not 30%
        self.assertEqual(gate(self._res(0.5, 0.49, 0.51), self._res(0.575, 0.57, 0.58, cpu="Y")), [])
        self.assertTrue(gate(self._res(0.5, 0.49, 0.51), self._res(0.65, 0.64, 0.66, cpu="Y")))

    def test_gate_holes_closed_d059(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        from speed_gate import gate

        b4 = self._res(0.975, 0.964, 0.984)
        # hole 1 (same machine): a win drifting to a CI that reaches 1 is a lost win (upper 1.02 must fail)
        self.assertTrue(any("lost" in p for p in gate(b4, self._res(1.0, 0.99, 1.02))))
        self.assertEqual(gate(b4, self._res(0.98, 0.97, 0.99)), [])
        # hole 2 (other machine): a small win is protected too, but only a clear loss (CI low >= 1) fails there
        self.assertTrue(any("lost" in p for p in gate(b4, self._res(1.02, 1.01, 1.03, cpu="Y"))))
        self.assertEqual(gate(b4, self._res(1.0, 0.99, 1.02, cpu="Y")), [])

    def test_control_rows_gate_only_on_baseline_machine(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        from speed_gate import gate

        def ctl(r, lo, hi, cpu="X"):
            res = self._res(r, lo, hi, cpu)
            res["rows"][0]["ratios"]["exc_max/c_O2"]["control"] = True
            return res
        # GitHub runner 2026-12-25: fast-math C got much faster on that CPU -> ratio vs the control rose 1.26 -> 2.16
        self.assertEqual(gate(ctl(1.26, 1.25, 1.27), ctl(2.16, 2.13, 2.19, cpu="Y")), [])
        # same machine: a control-row regression still fails (Excession itself got slower)
        self.assertTrue(gate(ctl(1.26, 1.25, 1.27), ctl(2.16, 2.13, 2.19)))
        # non-control rows on another CPU are still gated
        self.assertTrue(gate(self._res(0.5, 0.49, 0.51), self._res(0.65, 0.64, 0.66, cpu="Y")))


if __name__ == "__main__":
    unittest.main()

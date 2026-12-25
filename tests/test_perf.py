# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""perf-1 (D-050): typed lowering keeps behaviour; benchstats; bench --quick."""
import ast
import subprocess
import sys
import unittest
from pathlib import Path

from excession.benchstats import bootstrap_ci, geomean, ratio_ci
from excession.codegen import generate_python_ast
from excession.compiler import check_source, run_source

ROOT = Path(__file__).resolve().parent.parent


def _py(src: str) -> str:
    checked, diags = check_source(src, "t.exc")
    assert not diags, diags
    return ast.unparse(generate_python_ast(checked))


class TypedLoweringTest(unittest.TestCase):
    def test_float_ops_are_native_and_scalars_not_copied(self):
        code = _py("var a = 1.5\nlet b = a * 2.0 + a\nprint b\n")
        self.assertNotIn("_exc_mul", code)
        self.assertNotIn("_exc_add", code)
        self.assertNotIn("_exc_copy", code)
        self.assertEqual(run_source("var a = 1.5\nlet b = a * 2.0 + a\nprint b\n", capture_stdout=True).stdout, "4.5\n")

    def test_int_overflow_still_e030_with_same_span(self):
        for src, col in (("var x = 9223372036854775807\nlet y = x + 1\n", 9),
                         ("var x = -9223372036854775807\nlet y = x - 2\n", 9),
                         ("var x = 4611686018427387904\nlet y = 1 + x * 2\n", 13)):
            with self.subTest(src=src):
                res = run_source(src, "t.exc")
                self.assertFalse(res.ok)
                d = res.diagnostics[0]
                self.assertEqual((d.code, d.spans[0].line, d.spans[0].col), ("E030", 2, col))

    def test_nested_int_ops_and_edges(self):
        src = "var a = 9223372036854775806\nprint (a + 1) - (a - 5) * 1\nprint -9223372036854775807 - 1\n"
        self.assertEqual(run_source(src, capture_stdout=True).stdout, "6\n-9223372036854775808\n")

    def test_lists_and_records_still_copied(self):
        src = ("record P\n    x: Int\nvar a = [1, 2]\nvar b = a\nb.append(3)\nprint a.length()\n"
               "var p = P(x: 1)\nvar q = p\nq.x = 5\nprint p.x\n")
        self.assertIn("_exc_copy", _py(src))
        self.assertEqual(run_source(src, capture_stdout=True).stdout, "2\n1\n")

    def test_mixed_or_money_keeps_helper(self):
        self.assertIn("_exc_add", _py("let m = $1.50 + $2.25\nprint m\n"))


class BenchStatsTest(unittest.TestCase):
    def test_geomean(self):
        self.assertAlmostEqual(geomean([1.0, 4.0]), 2.0)
        with self.assertRaises(ValueError):
            geomean([1.0, 0.0])

    def test_bootstrap_deterministic_and_brackets_mean(self):
        xs = [1.0, 2.0, 3.0, 4.0, 5.0]
        lo, hi = bootstrap_ci(xs, seed=1)
        self.assertEqual((lo, hi), bootstrap_ci(xs, seed=1))
        self.assertTrue(lo <= 3.0 <= hi)

    def test_ratio_ci(self):
        r, lo, hi = ratio_ci([2.0, 2.0, 2.0], [1.0, 1.0, 1.0])
        self.assertAlmostEqual(r, 2.0)
        self.assertAlmostEqual(lo, 2.0)
        self.assertAlmostEqual(hi, 2.0)


class BenchQuickTest(unittest.TestCase):
    def test_bench_quick_runs_and_outputs_match(self):
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "bench.py"), "--quick", "--only", "b2_spectral"],
                             capture_output=True, text=True, timeout=120, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("geomean ratio", out.stdout)
        self.assertIn("95% CI", out.stdout)

    def test_every_benchmark_prints_exactly_what_its_cpython_reference_prints(self):
        for gai in sorted((ROOT / "bench").glob("*.exc")):
            with self.subTest(bench=gai.stem):
                ref = subprocess.run([sys.executable, str(gai.with_suffix(".py"))], capture_output=True, text=True,
                                     timeout=120, check=True).stdout
                got = run_source(gai.read_text(), gai.name, capture_stdout=True)
                self.assertTrue(got.ok, got.render_errors())
                self.assertEqual(got.stdout, ref)

    def test_l3_generator_makes_a_valid_program_of_the_asked_size(self):
        sys.path.insert(0, str(ROOT / "tools"))
        try:
            import bench
        finally:
            sys.path.pop(0)
        for n in (1000, 5000):
            src = bench.gen_l3(n)
            self.assertLessEqual(abs(len(src.splitlines()) - n), 12)
            self.assertEqual(check_source(src, "l3.exc")[1], [])


if __name__ == "__main__":
    unittest.main()


# Outputs below were produced by the pre-perf compiler (7a32d35), so they pin behaviour, not the new code.
_BASELINE_CASES = [
    ('var a = 3\nvar b = 4\nvar c = 5\nvar d = 6\nprint (a + b) * (c + d)\nprint (a * b - c) * (d - a) + (b + c) * (a - d)\nprint -7 div 2\nprint -7 mod 2\nprint 7 mod -2\nprint 7.0 / 2.0\n', '77\n-6\n-4\n1\n-1\n3.5\n', None),
    ('var m: List[List[Int]] = [[1, 2, 3], [4, 5, 6]]\nfn f() -> Int\n    m[0][1] = 99\n    return 1\nprint m[0][f()]\nprint m[1][2]\nvar xs = [1.5, 2.5]\nprint xs[1] / xs[0]\n', '2\n6\n1.6666666666666667\n', None),
    ('fn noisy(x: Float) -> Float\n    print x\n    return x\nprint noisy(1.0) / noisy(0.0)\n', '1.0\n0.0\n', ('E031', 4, 7, 'Cannot perform `/` with zero as the divisor.')),
    ('var x = -9223372036854775807 - 1\nvar y = -1\nprint x div y\n', '', ('E030', 3, 7, 'Whole number is too big to fit in 64 bits (limit is -9223372036854775808..9223372036854775807).')),
    ('var xs = [1, 2, 3]\nvar i = 3\nprint xs[i]\n', '', ('E050', 3, 7, 'Index 3 is out of range for a list with 3 items (valid positions are 0..2).')),
    ('var xs = [1, 2, 3]\nvar i = 0 - 1\nprint xs[i]\n', '', ('E050', 3, 7, 'Index -1 is out of range for a list with 3 items (valid positions are 0..2).')),
    ('var a = 5\nvar z = 0\nprint a mod z\n', '', ('E031', 3, 7, 'Cannot perform `mod` with zero as the divisor.')),
    ('use python "math"\nlet x: Int = math.factorial(25)\nprint x + 1\n', '', ('E030', 2, 1, 'Whole number is too big to fit in 64 bits (limit is -9223372036854775808..9223372036854775807).')),
    ('record P\n    x: Float\n    ys: List[Float]\nvar ps = [P(x: 1.0, ys: [2.0, 3.0]), P(x: 4.0, ys: [5.0])]\nvar t = 0.0\nvar i = 0\nwhile i < ps.length()\n    t = t + ps[i].x * ps[i].ys[0]\n    i = i + 1\nprint t\nlet q = ps[0].ys\nvar r = ps[0]\nr.x = 7.0\nprint ps[0].x\n', '22.0\n1.0\n', None),
]


class InlineDivIndexTest(unittest.TestCase):
    """D-051: inline `/`, `div`, `mod`, List[scalar] reads; adversarial cases from the D-050 review plan."""

    def test_identical_to_pre_perf_compiler(self):
        for src, out, diag in _BASELINE_CASES:
            with self.subTest(src=src.splitlines()[-1]):
                r = run_source(src, "t.exc", capture_stdout=True)
                self.assertEqual(r.stdout, out)
                d = r.diagnostics[0] if r.diagnostics else None
                got = (d.code, d.spans[0].line, d.spans[0].col, d.message) if d else None
                self.assertEqual(got, diag)

    def test_helpers_gone_from_hot_paths(self):
        code = _py("var a = 1.5\nvar b = 2.0\nvar xs = [1.0]\nvar i = 7\nprint a / b + xs[0]\nprint i div 2 + i mod 3\n")
        for helper in ("_exc_truediv", "_exc_div", "_exc_mod", "_exc_index_get"):
            self.assertNotIn(helper, code)

    def test_nested_temps_do_not_clobber(self):
        src = "fn f(x: Float) -> Float\n    return x\nprint (f(8.0) / f(2.0)) / (f(9.0) / f(3.0))\nprint (17 div 5) mod (9 div 4)\n"
        self.assertEqual(run_source(src, capture_stdout=True).stdout, "1.3333333333333333\n1\n")

    def test_call_in_later_index_keeps_copying_read(self):
        code = _py("var m: List[List[Int]] = [[1]]\nfn f() -> Int\n    return 0\nprint m[0][f()]\n")
        self.assertIn("_exc_index_get(m, 0", code)

    def test_codegen_emits_no_comprehensions(self):
        # The walrus temps would be illegal in a comprehension iterable; codegen must never emit one.
        src = (ROOT / "bench" / "b2_spectral.exc").read_text()
        tree = generate_python_ast(check_source(src, "b.exc")[0])
        self.assertFalse(any(isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Lambda))
                             for n in ast.walk(tree)))


# D-051 fresh-value copy elision: aliasing through returns, constructors and index reads (pre-perf output).
_BASELINE_CASES.append(('record Box\n    items: List[Int]\n    inner: List[List[Int]]\nfn same(xs: List[Int]) -> List[Int]\n    return xs\nfn grow(xs: List[Int]) -> List[Int]\n    var ys = xs\n    ys.append(7)\n    return ys\nvar a = [1]\nvar b = same(a)\nb.append(2)\nprint a.length()\nvar c = grow(a)\nprint a.length()\nprint c.length()\nvar l = [1]\nvar bx = Box(items: l, inner: [l, l])\nl.append(2)\nprint bx.items.length()\nvar r = bx.items\nr.append(5)\nprint bx.items.length()\nvar row = bx.inner[0]\nrow.append(9)\nprint bx.inner[0].length()\nprint bx.inner[1]\nvar bs = [bx, bx]\nvar q = bs[0]\nq.items.append(3)\nprint bs[0].items.length()\nprint bs[1].items\nvar bb = Box(items: bs[0].items, inner: [bs[1].items])\nbb.items.append(4)\nprint bs[0].items\nprint bb\n', '1\n1\n2\n1\n1\n1\n[1]\n1\n[1]\n[1]\nBox(items: [1, 4], inner: [[1]])\n', None))
# D-051 inline List[scalar] index assignment (pre-perf output).
_BASELINE_CASES.append(('var xs = [1, 2, 3]\nvar m: List[List[Float]] = [[1.0, 2.0], [3.0]]\nvar i = 1\nxs[i] = xs[0] + 10\nxs[i + 1] = 5\nm[1][0] = m[0][1] * 2.0\nm[i - 1][i] = 0.5\nprint xs\nprint m\nxs[3] = 1\n', '[1, 11, 5]\n[[1.0, 0.5], [4.0]]\n', ('E050', 10, 1, 'Index 3 is out of range for a list with 3 items (valid positions are 0..2).')))
_BASELINE_CASES.append(('var m: List[List[Int]] = [[1, 2]]\nm[0][2 - 0] = 4\n', '', ('E050', 2, 1, 'Index 2 is out of range for a list with 2 items (valid positions are 0..1).')))

# D-051 read-only callee borrow: impure callees (direct and transitive) must still get copies (pre-perf output).
_BORROW_SRC = 'record Box\n    items: List[Int]\nvar g: List[List[Int]] = [[1, 2], [3]]\nvar boxes = [Box(items: [1]), Box(items: [2])]\nfn poke() -> Int\n    g[0][0] = 100\n    return 0\nfn grow() -> Int\n    boxes[0].items.append(9)\n    return 0\nfn indirect() -> Int\n    return poke()\nfn reads_after_poke(xs: List[Int]) -> Int\n    let z = indirect()\n    return xs[0] + z\nfn reads_after_grow(b: Box) -> Int\n    let z = grow()\n    return b.items.length() + z\nfn sum(xs: List[Int]) -> Int\n    var t = 0\n    for x in xs\n        t = t + x\n    return t\nfn pass_on(b: Box) -> Int\n    return sum(b.items)\nfn keep(xs: List[Int]) -> List[Int]\n    return xs\nprint reads_after_poke(g[0])\nprint g[0][0]\nprint reads_after_grow(boxes[0])\nprint boxes[0].items.length()\nprint sum(g[1]) + pass_on(boxes[1])\nvar k = keep(g[1])\nk.append(4)\nprint g[1]\nprint sum(g[0])\n'
_BASELINE_CASES.append((_BORROW_SRC, '1\n100\n1\n2\n5\n[3]\n102\n', None))
# D-050 review plan, step 1: the callee replaces the row the caller indexes (m[0][f()]); Any flowing into Int.
_BASELINE_CASES.append(('var m: List[List[Int]] = [[1, 2], [3, 4]]\nfn f() -> Int\n    m[0][1] = 99\n    m[0] = [7, 8]\n    return 1\nprint m[0][f()]\nprint m[0][1]\n', '2\n8\n', None))
_BASELINE_CASES.append(('use python "math"\nlet a: Int = 9223372036854775807\nprint a - 1\nlet x: Int = math.floor(2.5)\nprint x + 1\nlet y = math.floor(2.5)\nprint y + 1\n', '9223372036854775806\n3\n3\n', None))


class ReadonlyBorrowTest(unittest.TestCase):
    def test_readonly_set_is_conservative(self):
        from excession.codegen import CodeGenerator
        checked, _ = check_source(_BORROW_SRC, "t.exc")
        self.assertEqual(sorted(CodeGenerator(checked).readonly_fns), ["keep", "pass_on", "sum"])

    def test_binary_trees_shape_not_copied_per_call(self):
        src = ("record Node\n    kids: List[Node]\nfn check(n: Node) -> Int\n    if n.kids.length() == 0\n"
               "        return 1\n    return 1 + check(n.kids[0]) + check(n.kids[1])\n"
               "print check(Node(kids: [Node(kids: []), Node(kids: [])]))\n")
        code = _py(src)
        self.assertNotIn("_exc_index_get", code)
        self.assertEqual(run_source(src, capture_stdout=True).stdout, "3\n")



class ParPrerequisiteTest(unittest.TestCase):
    """D-051: first `par` prerequisite (sonnet's finding, reproduced): ExcessionError must survive pickling."""

    def test_excession_error_pickle_round_trip(self):
        import pickle
        from excession.diagnostics import ExcessionError
        diags = run_source("print 1 div 0\n", "t.exc").diagnostics
        back = pickle.loads(pickle.dumps(ExcessionError(diags)))
        self.assertEqual([(d.code, d.spans[0].line, d.message) for d in back.diagnostics],
                         [(d.code, d.spans[0].line, d.message) for d in diags])
        self.assertEqual(str(back), str(ExcessionError(diags)))


class VersionSourceTest(unittest.TestCase):
    """D-051: one version source. pyproject must read it from excession/__init__.py, never hard-code it."""

    def test_pyproject_version_is_dynamic_from_package(self):
        import re
        from excession import __version__
        raw = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r'(?m)^version\s*=\s*"', raw), "pyproject.toml hard-codes a version")
        self.assertRegex(raw, r'(?m)^dynamic = \["version"\]')
        self.assertRegex(raw, r'(?m)^version = \{attr = "excession\.__version__"\}$')
        self.assertEqual(__version__, "0.2.1")

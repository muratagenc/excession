# Copyright 2026 Murat A. Genc. Apache-2.0.
"""perf-1 (D-050): typed lowering keeps behaviour; benchstats; bench --quick."""
import ast
import subprocess
import sys
import unittest
from pathlib import Path

from gencai.benchstats import bootstrap_ci, geomean, ratio_ci
from gencai.codegen import generate_python_ast
from gencai.compiler import check_source, run_source

ROOT = Path(__file__).resolve().parent.parent


def _py(src: str) -> str:
    checked, diags = check_source(src, "t.gai")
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
                res = run_source(src, "t.gai")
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
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "bench.py"), "--quick"],
                             capture_output=True, text=True, timeout=120, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("geomean ratio", out.stdout)
        self.assertIn("95% CI", out.stdout)


if __name__ == "__main__":
    unittest.main()

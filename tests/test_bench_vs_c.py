# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""tools/bench_vs_c.py output check (2026-12-25): C reference builds may contract to FMA in GNU mode even at -O2
(GitHub's ubuntu runner did), so they are compared within 1e-9; Excession builds must match exactly."""
import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bench_vs_c", Path(__file__).resolve().parents[1] / "tools" / "bench_vs_c.py")
bvc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bvc)

EXC = "-0.16907516382852447\n-0.16908313397892988\n"
C_FMA = "-0.16907516382852447\n-0.16908313397885638\n"   # gcc -O2 with FMA contraction, B1 5M steps


class BenchVsCOutputCheck(unittest.TestCase):
    def test_c_builds_allow_fma_last_digits(self):
        for build in ("c_O2", "c_O3_native", "c_O3_native_maxflags"):
            self.assertFalse(bvc.exact_float_for(build))
            self.assertTrue(bvc.same_output(EXC, C_FMA, exact_float=bvc.exact_float_for(build)))

    def test_excession_builds_must_be_exact(self):
        for build in ("exc_default", "exc_max"):
            self.assertTrue(bvc.exact_float_for(build))
            self.assertFalse(bvc.same_output(EXC, C_FMA, exact_float=True))

    def test_real_difference_still_caught(self):
        self.assertFalse(bvc.same_output(EXC, "-0.16907516382852447\n-0.1690831\n", exact_float=False))


if __name__ == "__main__":
    unittest.main()

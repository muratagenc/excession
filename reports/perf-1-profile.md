# perf-1 profile and before/after (2026-12-07)

Machine: Linux x86_64, CPython 3.12.3. Runner: `python3 tools/bench.py` (fresh process per run, paired and
alternating gencai/CPython, n = 10, 95% percentile bootstrap CI on log ratios, seed 0). Raw data:
`bench/results/2026-12-07-0.1.0-full.json`. Wall time includes gencai compile.

## Microbenchmark (python3 -m timeit, best of 7, variables not constants)
| expression | ns/op |
|---|---|
| `a + b` (floats) | 14.7 |
| `exc_add(a, b, 'f', 1, 1)` (floats) | 97.4 |
| `i + j` (ints) | 9.1 |
| `exc_add(i, j, 'f', 1, 1)` (ints) | 153 |

## Optimization 1 (D-050): typed arithmetic lowering + scalar copy elision
Float `+ - *` emit a plain BinOp; Int `+ - *` emit an inline E030 range check (helper only on overflow);
`_exc_copy` is skipped when the checker type is Int/Float/Bool/Str.

| bench | before (0.1.0 HEAD 7a32d35) | after | speed-up |
|---|---|---|---|
| B2 spectral-norm n=100, ratio vs CPython | 18.97× [18.65, 19.27] (1.143 s) | 8.06× [7.86, 8.30] (0.488 s) | 2.3× |

Outputs identical (1.6236365860627464, bit-equal to the CPython reference). 124/124 tests pass.

## Remaining hot spots (cProfile, B2 after optimization 1, tottime order)
1. `exc_truediv` — 800 001 calls, 0.85 s cumulative of 1.55 s profiled: isinstance chain + float() casts.
2. `isinstance` — 6.0 M calls (mostly from 1 and 3).
3. `exc_index_get` + `exc_index_ref` — 400 400 calls each, 0.41 s cumulative.
4. `exc_copy` on list results — 0.14 s.

Next (decided order): Float `/` inline zero check (must keep left-to-right evaluation), Int-index fast path for
`List[scalar]` reads, then B1/B3/B4 + L2/L3, compile cache, `par`.

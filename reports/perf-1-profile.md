# perf-1 profile and before/after (2026-12-07)

Machine: Linux x86_64, CPython 3.12.3. Runner: `python3 tools/bench.py` (fresh process per run, paired and
alternating gencai/CPython, n = 10, 95% percentile bootstrap CI on log ratios, seed 0). Raw data:
`bench/results/2026-12-07-0.1.0-full.json` (optimization 1) and the files named in the D-051 section. Wall time includes gencai compile.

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

## Optimization 2 (D-051): inline `/` `div` `mod`, scalar index paths, copy elision, compile cache, lazy imports

What changed (all keyed on checker types; Any/Unknown/Money/Qty keep the helpers): Float `/`, Int `div`/`mod`
inline with E031/E030 checks (left operand first); `List[scalar]` index read/store inline with the E050 helper
only on failure; live-slot reads for `m[i][j]` / `ps[i].x` only when no call can run after the slot is taken;
no second copy in `ExcRecord.__init__`; no copy of already-fresh values; shallow copies of `List[scalar]`;
borrowed (uncopied) list/record arguments to user functions that never write a top-level `var`; compile cache
(`gencai/compcache.py`); lazy imports; lexer tables hoisted. Behaviour pinned by `_BASELINE_CASES` in
`tests/test_perf.py` (expected outputs produced by the 7a32d35 compiler) plus every golden/seeded test.

Before = 0.1.0 compiler (git worktree at 7a32d35, `tools/bench.py --gencai-root`), after = perf-1 tree, same
runner, same machine, n = 10 fresh processes each, cache off unless stated.

| bench | before 7a32d35 | after (cache off) | after (cache warm) | gencai wall time before → after (cache off) |
|---|---|---|---|---|
| B1 n-body | 29.08× [28.76, 29.41] | 2.89× [2.83, 2.96] | 2.59× [2.51, 2.67] | 6.50 s → 0.64 s |
| B2 spectral-norm | 19.13× [18.84, 19.42] | 2.83× [2.80, 2.88] | 2.32× [2.30, 2.33] | 1.16 s → 0.17 s |
| B3 binary-trees | 117.26× [116.13, 118.44] | 2.92× [2.87, 2.97] | 2.78× [2.75, 2.80] | 24.74 s → 0.61 s |
| B4 fannkuch-redux | 12.71× [12.31, 13.08] | 3.06× [2.97, 3.15] | 3.07× [3.00, 3.15] | 13.76 s → 3.27 s |
| L2 interop | 7.03× [6.92, 7.13] | 3.42× [3.36, 3.47] | 2.83× [2.77, 2.89] | 0.28 s → 0.14 s |
| L3 check 1 001 lines | 0.145 s [0.142, 0.150] | 0.136 s [0.133, 0.138] | (check never cached) | |
| L3 check 5 009 lines | 0.394 s [0.390, 0.398] | 0.381 s [0.379, 0.382] | (check never cached) | |
| **B geomean** | **30.17×** | **2.92×** | **2.67×** | |

Wall-time medians are from the same JSON files (`gencai.median`). B3's 40× gain confirms gemini's prediction:
`ExcRecord.__init__` copied arguments the generated code had already copied, so building a tree was
O(depth · size). The per-optimization split inside D-051 was not measured separately (the steps were built in one
pass); only the D-050 step (B2 18.97× → 8.06×) has its own row. Lexer hoisting + lazy imports only move L3/start-up
(L3 −3 to −6 %, CIs disjoint).

## Remaining hot spots (cProfile, after D-051)
1. **B4 fannkuch** (the only task over the 3× cap): 6.2 s profiled, 4.66 s inside the generated module itself and
   25.8 M `len()` calls (1.44 s) from inline bounds checks. Next: hoist `len()` of a list that the loop body cannot
   resize (no `append`/`pop`/assignment to it in the loop), keep the E050 path.
2. Start-up: `import gencai.__main__` ≈ 9 ms (argparse 7 ms of it); B2 and L2 CPython runs are 0.04–0.06 s, so
   start-up + compile is a large share of their ratio (cache warm removes 0.03 s on B2).
3. `exc_copy_flat`: 362 880 calls on B4 (permutation copies; needed by value semantics).

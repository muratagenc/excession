# native-3b research: how languages match or beat C on B1-B4, and what Excession can use (2026-12-25)

Copyright 2026 Murat A. Genc. Apache-2.0. Written for D-062 / D-063 (brief step 1). Time-boxed. Labels:
**[checked]** = I read the source or ran the command; **[unverified]** = from memory or a snippet I did not open;
**[hypothesis]** = not measured yet.

## 1. What the fastest published programs actually do

| Task | Entry | What it does | Exact (same bits as plain C)? | Source |
|---|---|---|---|---|
| spectral-norm | C gcc #6 | AVX intrinsics (`__m256d eval_A(...)`), **approximate reciprocal** `_mm_rcp_ps` refined with a Goldschmidt-style step, OpenMP `#pragma omp parallel for schedule(static)`, `-O3 -march=ivybridge -fopenmp` | **No**: rcp + refinement is not the correctly rounded IEEE division | [checked] page source via fetch, [1] |
| n-body | C gcc #8 | Plain scalar C, `double mag = dt / (dsq * sqrt(dsq));`, no intrinsics, no threads, `-O3 -march=ivybridge` | Yes | [checked] page source via fetch, [2] |
| spectral-norm (table) | C gcc #6 fastest at 0.40 s elapsed / 1.59 s CPU in the 25.03 snapshot | | | [checked] table snippet, [3]; I did not open the measurement page |
| binary-trees | fastest C/C++/Rust entries use a pool/arena allocator (bench/c/b3_binary_trees.c `-DPOOL` models this) | | yes (integers) | [unverified] for the current entries; the project's pool control is [checked] (SCORECARD §6b) |
| fannkuch-redux | top entries use permutation tricks + threads | | yes (integers) | [unverified] |

Conclusions:
- **B2:** the top C wins mainly with (a) SIMD over 4 rows/columns at once, (b) an *approximate* divide, (c) all cores.
  Only (a) is exact. (b) changes results, so it is fast-math territory (owner rule: never at default levels).
  (c) is native-2c (threads) and gets separate all-core rows.
- **B1:** the fastest C n-body is scalar and exact. "Faster than C" on B1 comes from layout (SoA in the split nest,
  D-061) and code shape, not from an unsafe trick.
- Fast-math gap on B2 in our own data: `c_O3_native_fastmath` is 4.07x faster than `exc -O max`
  (bench/results/2026-12-24-native1-vs-c.json, gemini's check). It is almost entirely *vectorization that gcc is
  not allowed to do without reassociation*. Row blocking (below) gets most of it back **without** reassociation.

## 2. Levers Excession has and C (as written) does not

| Lever | Why C lacks it by default | Exact? | Excession status |
|---|---|---|---|
| **Value semantics / no aliasing** (D-033) | C pointers may alias; `restrict` is opt-in and rarely written | yes | used by the split (D-060) and row blocking (D-062: OUT != read lists, checked at run time) |
| **Whole-program view of pure scalar functions** | C needs `static inline` + the optimizer's goodwill | yes | row kernel inlines pure Float functions (`eval_a`) into SIMD lanes |
| **Cross-row vectorization of a reduction** | gcc vectorizes the inner `j` sum only with `-ffast-math` (reassociation); across rows it would need loop interchange + unroll-and-jam it does not do for this nest. [checked] The `restrict` control runs at the same speed as plain C: Excession 0.318x vs 0.319x C -O3 -march=native (SCORECARD §6b, 2026-12-25) | **yes**: one lane = one row, same op order | **implemented** (D-063) |
| Run-time CPU dispatch | C programmers rarely write `target_clones` | yes | D-061 (split) and D-063 (rows: `target("arch=x86-64-v3")` + `__builtin_cpu_supports`) |
| Known bounds / hoisted checks | n/a (C has no checks) | yes | D-057 |
| Purity -> auto-parallel | needs OpenMP pragmas in C | yes if each row is independent (B2 rows are) | native-2c, after this step |
| PGO (`-fprofile-generate/-use`) | available to C too | gcc enables `-fbranch-probabilities -fvpt -funroll-loops -fpeel-loops -ftracer` with `-fprofile-use` [unverified: 2011 gcc-help thread [4], gcc manual [5]] | **not in -O max** (D-062 §5); only with a matching C PGO row |

## 3. Fairness (what a "faster than C" row means)
- Claim baseline stays the idiomatic C in bench/c/ at `-O2` and `-O3 -march=native` (owner rule 12-14), 95% CI upper
  bound < 1 with paired process-level repetition (Kalibera & Jones, ISMM 2013, doi:10.1145/2464157.2464160 [6]).
- Controls published next to the claim, never as claims (tools/bench_vs_c.py `is_control`): pool allocator (B3),
  int32 (B4), fast-math, **new: C with `restrict` (B2)** and **new: hand-row-blocked C** (`c_O2_handrows`,
  bench/c/b2_spectral_rows.c). If hand C matches Excession, the honest wording is "faster than idiomatic C; equal to
  hand-vectorized C".
- B1 `restrict` control: not added. bench/c/b1_nbody.c keeps the bodies in a local array in `main` (no pointer
  parameters), so `restrict` has nothing to qualify. [checked] bench/c/b1_nbody.c:8-48.

## 4. Ranked levers (expected gain, risk) and what this session did

| Rank | Lever | Expected | Risk | Done? |
|---|---|---|---|---|
| 1 | B2 exact row blocking (W=4 in x86-64-v3 kernel, W=2 baseline) | ~3x on B2 (hand C 0.28-0.33x) | low: restricted form, scalar fallback on any doubt | **yes**, D-063 |
| 2 | B1 SoA inside split nests (D-061) | ~5% (hand C 0.92x) | medium (layout pass) | no, next step |
| 3 | Threads (native-2c), rows are independent in B2 | ~cores x on B2 all-core rows | medium (determinism) | no |
| 4 | B3 inline fixed-arity record slots | closes part of the 1.7-2.1x pool gap; native-2b says ~1.5x floor | medium | no |
| 5 | PGO as explicit `--pgo` | unknown [hypothesis] | reproducibility | no (needs C PGO row) |
| — | rcp/rsqrt approximations, reassociated sums | large | **changes output** | rejected for default/max; `-Ofast` only, never a claim |

The research did not change D-062's order: the exact cross-row vectorization was the best measured lever.

## Sources
1. The Computer Language Benchmarks Game, spectral-norm C gcc #6 program page:
   https://benchmarksgame-team.pages.debian.net/benchmarksgame/program/spectralnorm-gcc-6.html (fetched 2026-12-25)
2. Same site, n-body C gcc #8: https://benchmarksgame-team.pages.debian.net/benchmarksgame/program/nbody-gcc-8.html
   (fetched 2026-12-25)
3. Same site, spectral-norm performance table:
   https://benchmarksgame-team.pages.debian.net/benchmarksgame/performance/spectralnorm (search snippet only)
4. gcc-help, "Details on -fprofile-use and associated optimization flags", June 2011:
   https://gcc.gnu.org/pipermail/gcc-help/2011-June/099242.html [unverified: search snippet only]
5. GCC manual, Options That Control Optimization: https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html
   [unverified for the exact flag list in gcc 13]
6. T. Kalibera, R. Jones, "Rigorous Benchmarking in Reasonable Time", ISMM 2013, pp. 63-74,
   doi:10.1145/2464157.2464160 (abstract checked: https://kar.kent.ac.uk/id/document/3127886)

# Brief: perf-1 — gencai 0.1.1: measure, then optimize (Murat's order, 2026-12-07)

## Step / Goal
Murat: "we need to work on the next version of gencai, optimize the code."
Next version = **0.1.1** (ROADMAP Phase 1b, P1-5 + P1-6). Make gencai programs and the gencai toolchain faster,
proven by numbers. Order: MEASURE FIRST, then optimize the hottest paths, then measure again.

## Decision mandate
Force a decision on every point; no OPEN/pending. Vision goals are constraints, never rejected.

## Build (in this order)
1. **Benchmarks (P1-5):** `bench/` with B1–B4 (n-body, spectral-norm, binary-trees, fannkuch-redux) written in
   gencai + reference CPython versions, plus L2 (interop) and L3 (compile latency, 1 000 and 5 000 lines).
   Kalibera–Jones style repeated runs, 95% CI, raw data in `bench/results/` with date, machine (`gencai hw`),
   Python version. One command runs it all (e.g. `gencai bench` or `tools/bench.py`); a `--quick` mode for CI.
2. **Profile** compiler (lexer/parser/checker/codegen) and generated code + runtime (money, checks) with cProfile
   on the benchmarks; write the top hot spots into `reports/perf-1-profile.md`.
3. **Optimize** the hot spots without changing behaviour: e.g. faster lexer (precompiled regex/tables),
   fewer AST passes, cheaper runtime checks in generated code (hoist/skip proven-safe checks), cached compiles
   (content-hash cache of generated Python under the user cache dir, safe invalidation), lazy imports for
   fast startup, `__slots__`. Each optimization must keep ALL tests + golden outputs identical.
4. **`par for` / `par map` / `par reduce` (P1-6)** over CPU processes as specified in ROADMAP (purity check,
   `gencai/par_runtime.py`, definitions-only initializer, fork + spawn tests, threshold from `gencai hw --calibrate`).
   Worker count must respect the settings file from hw-tune-1 if present.
5. **SCORECARD.md**: publish the measured rows (B1–B4 checks on/off, L2, L3 cold, C1) and before/after numbers
   for every optimization. Budget: ≤ 1.5× CPython geomean, no task > 3×. If over budget, say so honestly and
   record the switch rule; no speed claim anywhere that is not in SCORECARD.

## Acceptance
- `python3 -m unittest discover -s tests -t .` passes (new tests for cache invalidation, par equivalence, bench --quick).
- Before/after table in `reports/perf-1-profile.md`; SCORECARD rows filled with CI.
- Version bumped to 0.1.1 in one place, CHANGELOG/ROADMAP status updated, decision in decisions.md.

## Rules
- Branch `perf-1` (created from `hw-tune-1`). Commit locally only; no push, no release, no tag.
- stdlib only (D-017). Credit: Murat A. Genc (@muratagenc) creator, owner and lead designer.
- Do not touch the stash or tests/test_seeded_errors.py.
- Rule 2: `benchstats` (Kalibera–Jones, geomean, bootstrap CI) is a sharedlib copy candidate — decide.

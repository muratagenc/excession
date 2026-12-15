# speed-c-1 brief (2026-12-14) — "gencai must be faster than C" (Murat A. Genc, owner decision, fixed)

Owner order: gencai must run FASTER THAN C. The goal is fixed (decision mandate: constrain, never reject).
Today (measured 2026-12-14): B1 n-body gencai 0.69 s vs CPython 0.23 s (0.1.1 branch); C is ~100x faster than CPython here.

Decide, with numbers and sources:
1. The honest definition of "faster than C": which benchmarks (B1-B4 + new ones that represent gencai's users: money/
   ledger, data/CSV, AI/array work), which C reference (gcc/clang -O2 and -O3 -march=native, same algorithm, idiomatic C),
   single-thread vs all-core rows, how measured (median of N, machine recorded). Claims only from SCORECARD rows.
2. The levers that can actually beat C, ranked by expected gain/cost, with published evidence for each, e.g.:
   no-aliasing by value semantics (what Fortran/Rust gain over C), automatic parallelism from effect info (C is
   single-threaded unless hand-written), automatic SIMD/vectorization, whole-program specialization and inlining,
   profile-guided optimization from real runs, arena/region allocation (B3), fused array loops (vs naive C loops),
   GPU offload for array code (Track A). Say which need the 0.3 IR -> C path and which need LLVM/MLIR.
3. Changes to ROADMAP: where each lever lands (0.3, 0.3.x, 0.5...), Fibonacci points, and a switch rule if a gate misses.
4. The first measurable milestone (which benchmark beats which C row in which version).
Output: debates/speed-c-1-decision.md + ROADMAP/VISION/SCORECARD edits (docs only, no compiler code in this step).
Queue placement: the team decides (default: right after vision-ai-1, before hw-live-1).

## Added (Murat, 2026-12-14, fixed): hand-written assembly for bottlenecks
Allowed for measured hot spots, compatible with Linux/Windows/macOS: x86-64 + ARM64, System V + Windows x64 ABIs,
ELF/PE/Mach-O. Decide: which kernels (if any) justify asm vs C intrinsics vs compiler auto-vectorization (with evidence),
the toolchain (e.g. one assembler syntax that builds on all three OSes, or per-target files), runtime CPU dispatch,
mandatory portable fallback + equality tests, CI on all OS/arch combos, and the "delete if not faster" rule.

## Added (Murat, 2026-12-14, fixed): ALWAYS faster than C, for every future feature
Design the permanent CI speed gate: benchmark set (B-tasks + stdlib + new feature rows), C references, noise control
(median of N, CI on ratio, pinned machine or relative-to-C ratios), what blocks a merge (any regression vs last release;
any lost "faster than C" row), the Murat-approval exception, and how each future brief must declare speed impact.
Before 0.3 (no native back end) the gate tracks rows and blocks regressions; from 0.3 it enforces "faster than C".

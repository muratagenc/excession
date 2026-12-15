# native-2 brief (queued 2026-12-14 by [opus], from the native-1 close-out, D-055/D-056)

## Step / Goal
Close the measured gaps between Excession native and C, one lever per session. Each session lands one lever, adds
before/after rows to SCORECARD §6b (`python3 tools/bench.py --vs-c --runs 11`) and keeps every native differential
test byte-identical. The owner's rule is "always faster than C". After the native-1 close-out (D-056), Excession is
faster than C on B3 only (against malloc/free C). B1, B2 and B4 are behind.

## 1. VISION item(s) served
Goal 6 (speed), sharpened by the owner orders of 2026-12-14: "faster than C", "always faster than C for every new
feature" and "compiled language".

## 2. Evidence or measured need
SCORECARD §6b, native-1 close-out rows (2026-12-14, Ryzen 3 5425U, gcc 13.3):
- B1 n-body: about 1.13x C -O2 (slower).
- B2 spectral-norm: about 1.09-1.12x (slower).
- B3 binary-trees: about 0.52x malloc/free C, but about 4.4x pool-allocator C.
- B4 fannkuch: the earlier win came from 32-bit elements in our C reference. With int64 elements (the same as
  Excession `Int`) it is about a tie or slower. See reports/native-1-b4.md.

## 3. Levers (one per session, in this order)
- **(a) native-2a: bounds-check hoisting and flat lists (B1, B2, B4).** Prove `0 <= i < len` for the induction
  variables of `while i < n` loops over lists whose length does not change in the loop, and drop the per-access check.
  Store `List[Int]`, `List[Float]` and `List[record of scalars]` as flat C arrays instead of 8-byte value slots.
  Target: B1 and B2 at or below 1.0x C -O2, and B4 below 1.0x with the int64 C reference.
- **(b) native-2b: pool-style allocation for trees (B3 vs pool C).** Use size-class free lists inside the arena, and
  make whole-tree release O(1) when a tree does not escape. Target: below 1.0x the pool-allocator C control.
- **(c) native-2c: deterministic all-core loops.** Run pure loops with index-disjoint writes using fixed chunking
  and a fixed combine order (Int reductions only; Float reductions only with a fixed tree order that the Python path
  reproduces). Use C11 threads or pthreads, or Win32 threads, never OpenMP. Report all-core rows separately, with a
  parallel-C (pthreads) control row. Output must be bit-identical on 1 thread and on N threads, checked over 20
  repeats.
- **(d) native-2d: MSVC `cl` support, and Money/Decimal in C.**

## 4. Misuse error codes & fixes
No new language surface. E060 (`--backend=native` but not native) keeps its message. A new subset gap must give a
`--verbose` reason.

## 5. Cognitive Dimensions note
These are speed changes only, so nothing changes for users. The cost is compiler complexity in cgen.py. Each lever
must stay under about 300 lines or be split.

## 6. Out of scope
SIMD intrinsics and hand-written assembly. These are allowed by the owner but need a portable fallback, CPU dispatch
and a row proving they beat the fallback, so they come after (a)-(c). PGO, GPU, and native Str methods are also out.

## 7. Shared library question (Rule 2)
The parallel-chunking scheduler is generic, so copy it into sharedlib with its test after (c). The bounds-check prover
is specific to Excession's IR, so it stays here.

## 8. Acceptance checks
- `python3 -m unittest discover -s tests -t .` passes, including tests/test_native.py (differential tests and
  random-expression tests).
- `python3 tools/bench.py --vs-c --runs 11`: the lever's target row has a CI upper bound < 1. No other row regresses
  by more than 10%; `tools/speed_gate.py` checks this.
- SCORECARD §6b, decisions.md and CHANGELOG are updated.

## Added by Claude Code for Murat (2026-12-14, fixed owner decisions)
- Murat: "faster than C has to be implemented NOW". This session does levers (a) AND (b); (c) next session.
  Goal: every B1-B4 row below 1.0x C -O2 (CI upper bound < 1) single-thread, identical output.
- Owner decision (23:50) NOT YET DONE in native-1: familiar gcc flags. `exc` and `exc build` accept -O0 -O1 -O2 -O3 -Os
  -Ofast, -march=native/-march=X, -mtune=X, -o FILE, -g, -Wall, -Werror, -j N, -v (gcc meanings; default -O2;
  -Ofast opt-in, documented, may change last float digits). Keep `-O max`/`--optimize` as aliases. `exc --help` and
  usage must say `exc`, not `excession`.
- Team: small on purpose (Murat: reduce members if the team is slow).

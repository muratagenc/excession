# native-3b brief (2026-12-24): research-led "faster than C", tested examples, next version on GitHub

Owner (Murat A. Genc), fixed, see .debating.md "Owner decisions 2026-12-24": be cautious, faster than C, DEEP
RESEARCH how to accomplish it, adapt; ship multiple tested examples; push the new version to GitHub when done;
give a plain summary of what Excession can do. Decision mandate stands: end every point DECIDED.

## Where we are (2026-12-24, quiet machine, bench/results/2026-12-24-native1-vs-c.json, gate PASS)
Single thread, Excession / C (95% CI); claim only when the CI upper bound < 1:
- B1 n-body: -O default 0.98x [0.96, 1.02] vs C -O2 (no claim), 1.06x vs C -O3 -march=native; -O max 0.95x vs C -O2
  (claimed), 1.02x vs C -O3 native (slower).
- B2 spectral-norm: 1.02x vs C -O2, 1.04x vs C -O3 native (slower at both levels).
- B3 binary-trees: 0.25x vs malloc C (claimed), but 2.1-2.6x SLOWER than the pool-allocator C control.
- B4 fannkuch: 0.99x default, 0.91x max (claimed).
native-3a (D-060/D-061, commit e797715): exact loop split + target_clones hot nest; plan was next: SoA inside split
nests (B1), B2 ablation, B3 inline slots, native-2c threads.

## Do this session, in order (small, reversible steps; stop and record when a lever fails)
1. RESEARCH FIRST (write reports/native-3b-research.md, cite sources): how languages actually beat or match C on
   n-body / spectral-norm / binary-trees / fannkuch (Benchmarks Game top entries in C, C++, Rust, Fortran, Julia,
   Zig; their tricks: explicit SIMD, layout, arena allocation, loop order, reciprocal sqrt rules, unrolling, PGO);
   which wins come from language semantics Excession has and C lacks (no aliasing by default, immutability, value
   types, known bounds, whole-program view, purity -> auto-parallel), and what a fair "faster than C" comparison is
   (C -O2/-O3 -march=native; the hand-optimized C entries as a separate honest row). Also PGO (gcc
   -fprofile-generate/-use) as an `exc -O max` option if it is exact. Turn the findings into a ranked lever list
   with expected gain and risk; ADAPT the plan below if the research says another lever is better.
2. Implement the top levers for B1 and B2 (D-061 says SoA-in-split for B1; B2 hand ablation of the O3-clone first),
   exact output (no fast-math at -O2/-O3), measured on a quiet machine with tools/bench.py --vs-c --runs 7.
   Targets: B1 and B2 CI upper < 1 vs C -O2 at default level, and vs C -O3 -march=native at -O max.
3. B3: close the gap to the pool-allocator C control (inline slots / arena per D-060 §3) if research agrees.
4. Threads (native-2c) only if 1-3 are done: deterministic, bit-identical 1 vs N threads, separate rows.
5. EXAMPLES (owner order): grow examples/ to at least 10 programs that show what Excession can do (hello, fizzbuzz,
   money/units, trading rule, interop, plus new: records + lists, functions/recursion, string handling, error
   handling/contracts if supported, a numeric kernel that runs native and fast, a small simulation). Each with
   .expected.txt, a one-line comment saying what it shows, and a test that runs every example on the interpreter
   and natively at -O0/-O2/-O3 where native supports it, all outputs identical. examples/README.md lists them.
6. Version: decide the version number (0.2.0 proposed: native back end + gcc flags + speed work since 0.1.1), bump
   it, CHANGELOG/release notes, and a README section "What Excession can do" in plain words, with SCORECARD rows only
   (no claim without the CI rule; say plainly where Excession is still slower than C).
7. Update SCORECARD §6b, the speed gate baseline only for rows that improved on a quiet machine, decisions D-062+.
Tests: `bash tools/run-tests.sh` must pass. Do not push, tag or publish: Claude reviews, then pushes (owner order).
Rule 2 (shared library): answer for each new algorithm. Never call an LLM from Excession (owner rule 12-14).

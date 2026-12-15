# native-3 brief (2026-12-15) — close the last gaps to "faster than C" (Murat A. Genc, owner order, fixed)

Owner: "faster than C has to be implemented NOW"; "always faster than C". Small team (owner: reduce members if slow).
State after native-2 (SCORECARD §6b, D-057..D-059), single-thread vs C gcc -O2:
B1 n-body 1.01-1.02x (slower), B2 spectral-norm 1.01-1.02x (slower), B3 binary-trees 0.20x malloc-C but 1.76x
pool-allocator C, B4 fannkuch 0.90x (faster). vs -O3 -march=native: B1 1.09x, B2 1.03x.

## Build this session (in order; stop and record if a lever fails)
1. B1/B2 single-thread: find the remaining ~1-9% (inspect generated C vs bench/c/*.c with `gcc -S`/perf if
   available): struct-of-arrays for List[record of Float], `restrict` on all non-aliasing params, loop-invariant
   hoisting, avoiding copies in value semantics, -fno-semantic-interposition / LTO / static inline. Target < 1.0x vs
   C -O2 AND vs C -O3 -march=native, identical output (no fast-math at -O2/-O3).
2. B3 vs pool C: O(1) whole-tree release for non-escaping trees, size-class free lists. Target < 1.0x pool control.
3. native-2c: deterministic all-core loops (pthreads/Win32 threads, no OpenMP), bit-identical 1 vs N threads over 20
   repeats; all-core rows reported separately with a pthreads-C control row.
Update SCORECARD §6b rows, speed gate baseline, D-060+. Output identical on every golden test at every -O level.

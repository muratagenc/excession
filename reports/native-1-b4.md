# native-1 close-out: why does Excession beat C on B4 fannkuch? (plan step 2, [opus], 2026-12-14)

**Result: there are two effects, and neither is a language-level advantage.**
1. **At `-O default` the "win" was our C reference's fault.** `bench/c/b4_fannkuch.c` stored the permutation in
   32-bit `int` arrays, while Excession's `Int` is 64-bit. With `int64_t` elements (the same width as Excession), C -O2
   and Excession `-O default` tie: 0.989x, CI [0.968, 1.001], so this is **not** a win. The reference now uses `int64_t`.
   The 32-bit build stays as a labelled control row (`-DINT32`).
2. **At `-O max` the win survives the corrected reference**: 0.902x C -O2, and 0.916x C built with the exact `-O max`
   optimizer flags. The cause is `-funroll-loops`. Without it, Excession's code is as fast as C (about 178 ms each).
   With it, gcc speeds up Excession's generated loops by about 9% and C's loops by about 0. The mechanism inside gcc is
   unknown (hypothesis: the generated `while` loops have a shape the unroller handles better than the C `for`/`while`
   with `goto`). It is real and measured, but it depends on the compiler, so it may not hold on clang, on another gcc
   version or on another CPU.

D-056 records this, and SCORECARD §6b has the corrected rows.

## Method
- Machine: AMD Ryzen 3 5425U, governor performance, gcc 13.3.0, Linux x86_64, input n=10. Every variant prints the
  same output (md5 `323202fa...`).
- `perf stat` was **not available** (`kernel.perf_event_paranoid = 4`), and I did not change kernel settings. The
  evidence is controlled variants that each change one thing.

### 1. Quick check at -O2 (3 runs each, wall seconds)

| binary | change vs the native-1 reference | runs (s) |
|---|---|---|
| Excession `-O default` | n/a | 0.1707, 0.1707, 0.1712 |
| C reference (32-bit `int`, `memcpy`) | none | 0.1743, 0.1748, 0.1766 |
| C, copy loop instead of `memcpy` | copy only | 0.1755, 0.1755, 0.1769 |
| C, `int64_t` elements | **element width only** | 0.1713, 0.1714, 0.1727 |
| C, `int64_t` and copy loop | both | 0.1701, 0.1709, 0.1715 |

### 2. Isolating `-O max` (5 runs each, ms; C reference = int64 version)

| binary | flags | ms |
|---|---|---|
| Excession | `-O max` (includes `-funroll-loops`) | 159, 162, 163, 164, 167 |
| Excession | `-O max` minus `-funroll-loops` | 173, 178, 178, 178, 179 |
| C | the exact Excession `-O max` flags, including `-std=c11 -ffp-contract=off` | 173, 177, 178, 178, 179 |
| C | `-O3 -march=native -fno-math-errno -funroll-loops` | 171, 177, 179, 179, 179 |
| C | the same without `-funroll-loops` | 178, 180, 180, 180, 180 |

Reading: the ISO dialect and the FMA flag make no difference. Unrolling helps only the generated code.

### 3. Full harness (n=11, paired bootstrap 95% CI)
SCORECARD §6b, rows labelled "native-1 close-out". Raw data: bench/results/2026-12-14-native1-closeout-vs-c.json.

## What Excession still pays for on B4 (from the generated C)
- Every `perm[i]` access calls `xat()` with a bounds check, and every `+ 1` / `- 1` goes through
  `__builtin_*_overflow`.
- There is an arena mark and release on each inner loop iteration.
- List items are 8-byte value slots.

Excession ties int64 C even with all these costs, so native-2a (bounds-check hoisting, flat `List[Int]`) is the lever
for a win that does not depend on the unroller (hypothesis).

## Next measurements
- claude-code-1's verification: `perf stat` cycle and instruction counts on a machine that allows them.
- A clang row (`EXC_CC=clang`) to see whether the `-O max` win depends on gcc's unroller.

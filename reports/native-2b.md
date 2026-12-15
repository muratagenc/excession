# native-2b report: B3 allocation ablation and the B1 structure-of-arrays hand test (D-059)

Author of the measurements: [opus] (team leader), 2026-12-15. Machine: AMD Ryzen 3 5425U, governor performance,
gcc 13.3.0, Linux x86_64. **Not yet independently re-run** (claude-code-1 is asked to).

## 1. B3 binary-trees: what the gap to pool-allocator C is made of

Method: the C that `exc` generates for `bench/b3_binary_trees.exc` (max_depth 18, the benchmark size) was edited by
hand, one change at a time, and compiled with the default flags (`-std=c11 -ffp-contract=off -O2`). Every variant's
output was checked to be byte-identical (md5 `214c2316...`). Times: `/usr/bin/time`, 3-5 runs each, so these are
ablation numbers, not SCORECARD claims (resolution 10 ms).

| variant | what changed | time (s) | vs pool C (0.14 s) |
|---|---|---|---|
| generated (native-2a) | 1 record + 1 list block per node, leaves allocated | 0.68-0.70 | 4.9x |
| v2 | node record + kids list in one block | 0.49-0.50 | 3.5x |
| v1 | one shared static leaf (no allocation for the 50% of nodes that are leaves) | 0.41-0.42 | 3.0x |
| v12 | v1 + v2 | 0.33 | 2.4x |
| v123 | + one `len < 2` test instead of two `xat` bounds checks in `check` | 0.30-0.31 | 2.2x |
| v4 | + no overflow checks on `d - 1` and the `+` in `check` (not exact, ablation only) | 0.28 | 2.0x |
| v5 | v4 + 8-byte instead of 16-byte arena alignment | 0.28-0.30 | 2.0x (no gain) |
| v7 | v4 + list header stored inside the record (one load less per child) | 0.25-0.27 | 1.8x |
| v8 | v7 + pointer-bump arena (`xa_p`/`xa_end` instead of 5 globals per `xalloc`) | 0.20-0.22 | 1.5x |
| generated (native-2a) + pointer-bump arena only | | 0.54-0.56 | 4.0x |
| **generated (native-2b, built)** | shared leaf + one block per record + pointer-bump arena | **0.29-0.30** | **2.1x** |

System time and page faults are small (v7: user 0.23 s, sys 0.02 s; pool C: user 0.12 s), so the rest of the gap is
instructions per node, not memory mapping. `perf` is blocked on this machine (`perf_event_paranoid` = 4).

What was built (generic, exact under `exc FILE` *and* standalone `exc build` binaries):
1. pointer-bump arena (all programs);
2. a construction of a record type that no statement changes in place, whose fields are all literals, is one static
   object (sharing is invisible: values have no identity, D-033);
3. a record's list-literal fields are allocated in the record's own block.

Not built this session, with the reason:
- **v3 hoisted length check:** it fails *before* the left subtree's call instead of after. Under `exc FILE.exc` that
  is invisible (the run is replayed and only the missing output is printed, `native.run_native`), but a standalone
  `exc build` binary would print less before the error. It needs two-version code (fast path when `len >= 2`, the
  original code otherwise). Worth about 7%.
- **v4 overflow checks:** needs a range proof (`d - 1` with `d > 0` known from the `d == 0` early return cannot
  overflow; the `+` in `check` needs a size bound). Worth about 7%.
- **v7 inline list header:** changes the record's field layout (`XL` by value), so every field access, copy and
  assignment of a list field changes. Worth about 10%. Over the ~300-line limit together with the rest.

Even all of them together (v8) leave 1.5x. The remaining difference is the data structure the Excession program
uses: a growable `List[Node]` (length, capacity, data pointer, two slots) where the C program has two pointer
fields. Closing it needs either fixed-size lists or optional record fields in the language (VISION goal; a language
change, not a code generator change).

## 2. B1 n-body: the structure-of-arrays hand test (D-057 switch rule)

File: `reports/native-2b-b1-soa.c`. Same algorithm and float operation order as `bench/c/b1_nbody.c`; all variants
print the same bits as the reference (md5 `5c477988...` at 5 000 000 steps). Medians of 11 interleaved runs
(`time.perf_counter`, fresh process each):

| build | median (s) | vs C -O2 | vs C -O3 -march=native | min-max (s) |
|---|---|---|---|---|
| reference AoS, C -O2 | 0.2703 | 1.000 | 1.016 | 0.2676-0.2795 |
| plain SoA, -O2 | 0.2934 | **1.085 (slower)** | 1.102 | 0.2896-0.3014 |
| SoA + pair arrays, -O2 | 0.2736 | 1.012 (parity) | 1.028 | 0.2643-0.2895 |
| reference AoS, C -O3 -march=native | 0.2661 | 0.984 | 1.000 | 0.2644-0.2690 |
| SoA + pair arrays, -O3 -march=native | 0.2432 | **0.899** | **0.914** | 0.2413-0.2474 |

Result:
- H-2a-SoA as stated (plain SoA lets gcc vectorise the 3 axes) is **refuted**: 1.085x, slower.
- Splitting the pair loop (geometry of all 10 pairs first, then the updates in the original order) is at parity with
  baseline SSE2 and **0.90x C -O2 / 0.91x C -O3 -march=native with AVX2** (min-max ranges do not overlap the C rows).
  The win is wider SIMD on `sqrt`/`div`, i.e. the SIMD lever.
- D-057 switch rule applied: SoA is not below 0.98x at -O2, so **B1 goes to the SIMD lever**. Its first form needs
  no assembly: the pair-split transform plus runtime CPU dispatch (gcc/clang `target_clones` or a dispatcher over two
  compiled copies, portable fallback = the same C at baseline ISA, identical bits). See D-059.

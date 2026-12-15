# native-1 brief (2026-12-14) — "faster than C" must be implemented NOW (Murat A. Genc, owner order, fixed)

Owner order, verbatim: "no, 'faster than C' has to be implemented now". Earlier the same night: "Excession needs to be
faster than C" and "it will be always faster than C when we add new features". Decision mandate: build it, no rejection.
This pulls the roadmap's 0.3 native path forward (P3-2 C back end, the core of P3-6 parallelism, P3-7 benchmarks vs C).
Today: B1 n-body Excession 0.69 s vs CPython 0.23 s (Python host). Machine: 8 cores, gcc 13.3 (Linux).

## Build in this session (branch native-1, off rename-excession)
1. **Native back end for the typed subset** the examples and B1-B4 use (Int, Float, Bool, Str printing, records,
   List[T], let/var, while/for, if, functions, return, `math` calls mapped to C libm): Excession -> C -> machine code with
   the system C compiler (discover gcc/clang/cc; on Windows clang-cl/MSVC/`cl` if present). `exc FILE.exc` uses the native
   path automatically when the whole program is in the subset AND a C compiler exists; otherwise it runs as today (Python)
   with no output difference. `exc build FILE.exc` writes a native binary. Compiled binaries are cached (compcache).
   Same output byte-for-byte as the Python path on every golden test (tests run both paths). Money/Decimal and
   `use python` programs stay on the Python path for now (note in --verbose only).
2. **Use what C programmers usually leave on the table**, all safe by Excession's rules: value semantics -> `restrict`/
   no aliasing; `-O3 -march=native` (or the `exc hw`/tune-allowed CPU level) with portable fallback builds; pure loops
   whose iterations are independent (provable from the effect info) run on all allowed cores (C threads, no OpenMP
   dependency required); bounds checks hoisted out of loops where provable; arena allocation for short-lived records
   (B3). Correctness first: identical results, deterministic output order.
3. **Benchmarks vs C, honest**: add C reference programs for B1-B4 (same algorithm, idiomatic C, from the Benchmarks Game
   C versions where licensing allows, else written plainly) and measure: C -O2, C -O3 -march=native (single thread), and
   Excession native (single-thread AND all-core rows, reported separately). `tools/bench.py --vs-c`. Publish the rows
   in SCORECARD §6 with date/machine. "Faster than C" may be claimed ONLY for rows where it is measured (median of >=7,
   bootstrap CI) — say clearly which comparison (vs C -O2 single-thread, etc.).
4. **Speed gate (first version)**: CI job runs the benchmark set and fails if any row regresses > 10% vs the committed
   baseline, or a won "faster than C" row is lost (owner rule "always faster than C").
Target for this session: Excession native beats C -O2 on at least one B-task single-threaded or all-core, with every
golden test identical. If a task cannot win yet, record why and the next lever (native-2: SIMD multiversioning, PGO,
work-stealing pool, decimal C runtime for Money).

## Constraints
- Stdlib-only Python for the compiler (D-017). The C compiler is an optional system tool (fallback = Python path).
- No LLM calls anywhere (owner rule). Works on Linux/macOS/Windows (CI matrix); assembly only with portable fallback.
- Name: Excession, `exc`, `.exc` (D-054). Write decision D-055.

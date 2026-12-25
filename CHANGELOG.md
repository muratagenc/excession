# Excession changelog

Excession is created and owned by Murat Ahmet Genc (@muratagenc, muratagenc@gmail.com), its lead designer. Speed numbers here are only those
in SCORECARD.md §6.

## 0.2.1 (2026-12-25)

Licensing and contact release; the language and compiler are unchanged from 0.2.0.
- License is now **Apache-2.0 WITH LLVM-exception** (the license Swift and LLVM use; owner decision 2026-12-25).
  Same Apache-2.0 terms and patent grant, plus the LLVM exception: programs you compile with Excession may contain
  small parts of its runtime, and you may ship them without Excession's notice or license text.
- Owner name is written in full, Murat Ahmet Genc, with the contact address muratagenc@gmail.com in AUTHORS, NOTICE,
  README, package metadata (pyproject, .deb/.rpm maintainer, Debian copyright, snap) and the new SECURITY.md.
- CONTRIBUTING: contributions come in under the project license (inbound = outbound).

## 0.2.0 (2026-12-25)

Excession 0.2.0 is the first version that is a **compiled language** end to end. It adds the native back end through
C (native-1), the familiar gcc flags, and the native-2/3 speed work. Every program prints the same output and the same
errors as on the bootstrap path, at every `-O` level except the opt-in `-Ofast`. Linux only: macOS and Windows builds
are paused (owner decision 2026-12-25); their downloads stay at 0.1.1.

- **native-3b (D-062, D-063): spectral-norm about 3.2× faster than C, with exact output.** The compiler now runs a
  matrix-vector style reduction 4 rows at a time in AVX2 code, or 2 rows at a time without AVX2. Each SIMD lane is
  one row and does that row's operations in the original order, so the result has the same bits as C -O2. The
  compiler picks AVX2 at run time with a CPU check. SCORECARD §6b, fresh confirm run, n=7:
  - B2 `-O default` is 0.315× the time of C -O2 [0.313, 0.318]; it was 1.020×.
  - B2 `-O max` is 0.319× the time of C -O3 -march=native [0.317, 0.320].
  - Controls: C with `restrict` is no faster than plain C. Hand-vectorized C is about equal (Excession 0.95× of it).
    Fast-math C (different output) is still 1.25× faster.
- **Where Excession is still slower than or equal to C (single thread):**
  - B1 n-body is only claimed at `-O max` vs C -O2 (0.93×). It ties C at `-O default`, and against C -O3
    -march=native the CI still reaches 1.
  - B4 at `-O default` ties C.
  - B3 binary-trees is 0.24× malloc/free C, but 1.8-2.2× slower than pool-allocator C.
  - There are no multi-core rows yet.
- **Examples:** 13 tested example programs (examples/README.md). Every one is run by the test suite on the bootstrap
  path and natively at -O0/-O2/-O3 where native supports it, with identical output.
- Fix: generated C stays clean under `-Wall -Werror` when the program has no row-blocked loop.

### Also new in 0.2.0: the native back end (built after the 0.1.1 release)

- **native-2a (D-057): cheaper exact checks; B4 now faster than C at the default level.** Division by zero is tested as
  one integer branch, `math.sqrt` checks only `x < 0`, and loops that cannot allocate no longer mark/release the arena.
  Same output and errors. SCORECARD §6b (gcc -O2, n=11): B1 1.137× → 1.021×, B2 1.117× → 1.023×, B4 0.989× → 0.975×
  (faster than C), B3 0.555×.
- **native-2b (D-059): binary trees 2.3× faster.** A record built only from literals, of a type the program never
  changes in place, is now one shared constant (no allocation). A record and its list-literal fields take one
  allocation, and the arena bumps a pointer. Same output and errors. SCORECARD §6b (gcc -O2, n=11): B3 0.555× →
  0.240× malloc C. Against pool-allocator C it is still slower: 4.55× → 2.08×. B1/B2 unchanged. B4 0.990×, a
  thin margin (a rerun gave 0.997×, CI reaching 1). The speed gate now counts a win as lost when its CI reaches 1.
- **gcc flags (D-058):** `exc` and `exc build` accept `-O0 -O1 -O2 -O3 -Os -Ofast -march= -mtune= -g -Wall -Werror -o -j -v`
  with gcc's meanings. **Change:** `-O3` now means gcc's `-O3`; the old "every lever" level is `-O max`. `-o FILE` on
  `exc FILE.exc` builds without running. `exc --help` says `exc`. The generated C now compiles cleanly under `-Wall -Werror`.
- **Excession is now compiled to native code (native-1, D-055).** `exc FILE.exc` compiles the program through C with
  the system C compiler (cached) and runs it; `exc build FILE.exc [-o OUT]` writes the executable; `-O debug|default|max`
  (`-O0`/`-O2`/`-O3`) picks the optimize level with identical results. Output and errors are byte-identical to the
  bootstrap path (tests run both). Money, units, `use python` modules other than `math` and text methods still use the
  bootstrap path (`--verbose` shows it); `--backend=native` makes that an error (E060).
- First measured rows vs C (SCORECARD §6b, corrected by the native-1 close-out, D-056): faster than malloc/free gcc -O2
  C on B3 binary-trees (0.52×; 4.3× slower than pool-allocator C); B4 fannkuch: `-O max` 0.90× C -O2 (cause: gcc's
  loop unroller, reports/native-1-b4.md), `-O default` ties C once the C reference uses 64-bit ints like Excession;
  slower on B1 n-body (1.13×) and B2 spectral-norm (1.10×). `tools/bench.py --vs-c` also measures fast-math C as a
  control (not output-identical). Random-expression differential test for the native path.
- Faster generated code (D-050, D-051): typed arithmetic, division and index operations are emitted inline,
  with the same E030/E031/E050 errors at the same positions. Values that are already fresh are not copied again,
  and records no longer copy their fields twice. B1–B4 geomean vs CPython: 30.17× in 0.1.0, 2.92× now
  (SCORECARD §6). The 1.5× budget is not met yet.

## 0.1.1 (2026-12-14, released on GitHub)

Name: the language is **Excession** again (D-054): command `exc`, files `.exc`, run a program with `exc hello.exc`.
The short-lived name "gencai" (Dec 7-14) and `.gai` files are gone.

Language: no change. Every program prints the same output and the same errors as in 0.1.0.

- Compile cache for `exc FILE.exc` (D-051): unchanged programs skip lex/parse/check/codegen. It lives in the
  `cache_dir` setting or the user cache folder. Programs with errors are never cached. `EXCESSION_CACHE=off` turns
  it off.
- Faster start-up: commands import only what they need.
- Benchmarks: `python3 tools/bench.py [--quick] [--l3] [--cache off|warm]` runs B1–B4, L2 and L3 against CPython
  reference programs in `bench/`, with 95% bootstrap CIs. Raw data goes in `bench/results/`.
- Packaging: the version lives only in `excession/__init__.py`; `pyproject.toml` reads it (dynamic version).
- hw-fix-1 (D-053): the one-time `exc tune` tip keeps its marker in the cache folder, and `exc FILE.exc` no
  longer imports `excession.tune` once the tip was shown (12.235 → 0.287 ms per interactive run, SCORECARD §6).
  `exc tune --json` never writes; its errors are JSON with exit code 1. `CI=0/false/no` is not CI. A failed tune
  save removes its half-written file and exits 1. Tune files record the hardware fingerprint, stop applying on other
  hardware, and all merge (newest wins per key); `EXCESSION_*` variables count as user caps. `install.sh` and `uninstall.sh`
  refuse a non-empty data folder that holds no Excession install. On a machine already tuned at install, the tip
  marker is written silently on the first run, so later runs skip the tune import too (12.244 → 0.266 ms). `tools/run-tests.sh` runs the full suite.
- Downloads and stores (D-052): every release carries stable-named downloads for Windows (`.msi` + `.zip`, x64 and
  ARM64), macOS (`.pkg` + `.tar.gz`, Apple Silicon and Intel) and Linux (`.deb`, `.rpm`, `.tar.gz`), plus wheel, sdist
  and `SHA256SUMS.txt`. 0.1.1 is published on GitHub only; store
  publishing (PyPI, Snap Store) waits for the owner, and `publish.yml` skips cleanly without store secrets.
  Fixed: `build-deb` crashed on the renamed man page, which would have failed every Linux release build.
- CI: `tools/validate-yaml.py --require` fails when PyYAML is missing instead of silently skipping; a new
  `workflow-yaml` job uses it. The snap smoke test now saves `hw.json` inside the strict snap. Fixed a flaky tune
  test that mistook a random temp folder name (`…k2x2…`) for a speed claim.
- Planned before release (perf-2): `par for` / `par map` / `par reduce` (P1-6) and the checks-off benchmark rows.

## 0.1.0

First public release. See decisions.md D-001..D-049.

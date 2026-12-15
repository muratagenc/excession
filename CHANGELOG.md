# Excession changelog

Excession is created and owned by Murat A. Genc (@muratagenc), its lead designer. Speed numbers here are only those
in SCORECARD.md §6.

## 0.1.1 (unreleased; perf-1 done, perf-2 with `par` still to come)

Name: the language is **Excession** again (D-054): command `exc`, files `.exc`, run a program with `exc hello.exc`.
The short-lived name "gencai" (Dec 7-14) and `.gai` files are gone.

Language: no change. Every program prints the same output and the same errors as in 0.1.0.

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
- CI speed gate (tools/speed_gate.py) on Excession/C ratios.

- Faster generated code (D-050, D-051): typed arithmetic, division and index operations are emitted inline,
  with the same E030/E031/E050 errors at the same positions. Values that are already fresh are not copied again,
  and records no longer copy their fields twice. B1–B4 geomean vs CPython: 30.17× in 0.1.0, 2.92× now
  (SCORECARD §6). The 1.5× budget is not met yet.
- Compile cache for `gencai run` (D-051): unchanged programs skip lex/parse/check/codegen. It lives in the
  `cache_dir` setting or the user cache folder. Programs with errors are never cached. `GENCAI_CACHE=off` turns
  it off.
- Faster start-up: commands import only what they need.
- Benchmarks: `python3 tools/bench.py [--quick] [--l3] [--cache off|warm]` runs B1–B4, L2 and L3 against CPython
  reference programs in `bench/`, with 95% bootstrap CIs. Raw data goes in `bench/results/`.
- Packaging: the version lives only in `gencai/__init__.py`; `pyproject.toml` reads it (dynamic version).
- hw-fix-1 (D-053): the one-time `gencai tune` tip keeps its marker in the cache folder, and `gencai run` no
  longer imports `gencai.tune` once the tip was shown (12.235 → 0.287 ms per interactive run, SCORECARD §6).
  `gencai tune --json` never writes; its errors are JSON with exit code 1. `CI=0/false/no` is not CI. A failed tune
  save removes its half-written file and exits 1. Tune files record the hardware fingerprint, stop applying on other
  hardware, and all merge (newest wins per key); `GENCAI_*` variables count as user caps. `install.sh` and `uninstall.sh`
  refuse a non-empty data folder that holds no gencai install. On a machine already tuned at install, the tip
  marker is written silently on the first run, so later runs skip the tune import too (12.244 → 0.266 ms). `tools/run-tests.sh` runs the full suite.
- Downloads and stores (D-052): every release carries stable-named downloads for Windows (`.msi` + `.zip`, x64 and
  ARM64), macOS (`.pkg` + `.tar.gz`, Apple Silicon and Intel) and Linux (`.deb`, `.rpm`, `.tar.gz`), plus wheel, sdist
  and `SHA256SUMS.txt`. After a release, `publish.yml` uploads the same wheel and sdist to PyPI (`pip install gencai`)
  and the snap to the Snap Store (`sudo snap install gencai`) once the owner's one-time store setup is done.
  Fixed: `build-deb` crashed on the renamed man page, which would have failed every Linux release build.
- CI: `tools/validate-yaml.py --require` fails when PyYAML is missing instead of silently skipping; a new
  `workflow-yaml` job uses it. The snap smoke test now saves `hw.json` inside the strict snap. Fixed a flaky tune
  test that mistook a random temp folder name (`…k2x2…`) for a speed claim.
- Planned before release (perf-2): `par for` / `par map` / `par reduce` (P1-6) and the checks-off benchmark rows.

## 0.1.0

First public release. See decisions.md D-001..D-049.

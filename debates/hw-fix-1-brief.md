# hw-fix-1 brief (2026-12-14) — queue step 2 of the gov-1 decision (debates/gov-1-decision.md, ruling A)

Owner: Murat A. Genc. This step was ordered by the team in gov-1; scope is fixed below, verbatim from the ruling.
Base: branch hw-fix-1 = publish-1 (which contains perf-1, version 0.1.1). Do NOT push, tag or release; Claude Code
reviews the build, then the 0.1.1 acceptance debate (queue step 4) decides.

## Fix list (one session; each item gets a FAILING-FIRST test)
1. Hint marker moves to the cache dir; test: fake TTYs, config dir byte-identical/not created.
2. `__main__.py:123`: check the marker before importing `gencai.tune` (lazy). Scorecard row: added `run` cost, target ≤ 1 ms over 0.1.0 baseline; measured before/after with the 7-run method above.
3. `--json` always means "no write", regardless of `GENCAI_TUNE`; `--json` error path prints valid JSON and exits non-zero.
4. `CI` counts only if not in {"", "0", "false", "no"}.
5. Partial tune write: on `OSError` remove the half file, message says so; test with `fh.write` raising.
6. Tune file records the hardware fingerprint; tune values stop applying on mismatch; only `settings.json`/env are user caps. Loader merges all tune files, newest wins per key; test key A then key B.
7. `install.sh:151` deletes only if `${DATA_DIR}/gencai/__init__.py` exists (else refuse); test with `GENCAI_DATA_DIR` = a temp folder holding a user file.
8. GPU test un-vacuated: `which` returns a fake `nvidia-smi` path.
macOS free RAM (`_free_ram` returns None on darwin): **accepted as a known gap** for 0.1.1 (no RAM suggestion is made, nothing wrong is written); goes into hw-live-1.

## Also (gov-1 ruling E)
Add tools/run-tests.sh (runs the full suite, prints the count, exits non-zero on any failure); checklist item D1 uses it.

## Done means
All 8 items with tests, tools/run-tests.sh rc=0, SCORECARD row for the run-path cost (item 2) with before/after numbers,
decision record D-0xx written in decisions, nothing outside gencai's own files changed.

# gov-1 decision — the team rules on Claude Code's solo decisions (2026-12-07)

Status: **decided**. Leader: [opus]. Owner, creator and lead designer of gencai: Murat A. Genc (@muratagenc).
Murat's own decisions 1–9 (gov-1 brief) are fixed constraints and are not re-ruled here.

## Evidence checked by the leader (review copy at 2e9e754)
| Check | Command | Result |
|---|---|---|
| Test count | `python3 -m unittest discover -s tests -t . > log 2>&1; rc=$?` | **115 tests, OK, rc=0** (confirms Claude Code's number) |
| Bare Enter at tune prompt | read `tune.py:318-324` (`_ask`) | anything except y/yes/a/all → "no". Default is no. |
| Hint writes to config dir unasked | read `tune.py:433-451` | **confirmed**: `mkdir` + `.tune-hint-shown` in config dir during `gencai run` |
| `GENCAI_TUNE=yes` beats `--json` | read `tune.py:304-312` | **confirmed**: yes-check runs before the json-check, so `--json` can write |
| `CI=false` counts as CI | `tune.py:311` `vars_map.get("CI")` | confirmed (minor) |
| Cost added to every `gencai run` | `import gencai.compiler, gencai.runtime` then time `import gencai.tune`, 7 runs | **median 11.76 ms (range 11.46–11.93)**, this machine. Makes a 5 ms per-run check impossible unless the import is lazy. |
| `exc-` asset names left | `grep exc- .github/workflows/release.yml` | lines 88, 111, 117 |
| Snap Python | `snapcraft.yaml:27` | `stage-packages: [python3-minimal]` (whether it lacks `decimal`/`json`/`urllib`: hypothesis; builder must prove with a snap smoke run) |
| Unguarded delete | `install.sh:151` | `rm -rf "${DATA_DIR}/gencai" "${DATA_DIR}/examples"` with no marker check; legacy delete at 209 IS marker-guarded (`excession/__main__.py`) |
| Machine-wide Ollama turn | `~/swhouse/libs/sharedlib/sharedlib/ollama.py:29,92-100` (read only) | lock file `${SHAREDLIB_CACHE:-~/.cache/sharedlib}/ollama.turn`, `fcntl.flock(LOCK_EX)`; uses `/api/tags`, `/api/ps` |

## Rulings
| | Ruling | Reason | Action |
|---|---|---|---|
| **A** hw-tune-1 push | **Ratify (keep), fix forward in new step `hw-fix-1` before 0.1.1** | Safety core holds (create-only `"x"`, checksum undo, no-TTY = no, Enter = no). Revert of public main is churn. But 6 real defects shipped, two of which break Murat's rule 2 / decision 8. | Run `hw-fix-1` (list below). The push itself is recorded as a process fault: future pushes are decisions (F). |
| **B** queue | **Amend** | See final queue. vision-ai-1 is docs-only and defines the rows hw-live-1 needs → moves before it. publish split so WiX can't block 0.1.1. llm-opt split: one brief was not one session. | Builder renames/splits brief files to match. |
| **C** briefs | **Amend** (exact text below) | "refreshes hw.json" breaks Murat rule 2; 5 ms target had no source; llm golden runs could repeat effects; winner's-curse in timing. | Builder applies the text verbatim. |
| **D** 0.1.1 acceptance | **Ratify with checklist below** | `install.sh` downloads `main`, so merging to main already ships (sonnet). | Tag and main must be the same CI-green SHA. |
| **E** process faults | **Adopt the 4 rules below** | Each fault gets a mechanical check, not a promise. | Builder adds `tools/run-tests.sh`. |
| **F** role | **Adopt boundary below** | Murat: "every decision… through the debate team." | — |

### hw-fix-1 (one session; each item gets a failing-first test)
1. Hint marker moves to the cache dir; test: fake TTYs, config dir byte-identical/not created.
2. `__main__.py:123`: check the marker before importing `gencai.tune` (lazy). Scorecard row: added `run` cost, target ≤ 1 ms over 0.1.0 baseline; measured before/after with the 7-run method above.
3. `--json` always means "no write", regardless of `GENCAI_TUNE`; `--json` error path prints valid JSON and exits non-zero.
4. `CI` counts only if not in {"", "0", "false", "no"}.
5. Partial tune write: on `OSError` remove the half file, message says so; test with `fh.write` raising.
6. Tune file records the hardware fingerprint; tune values stop applying on mismatch; only `settings.json`/env are user caps. Loader merges all tune files, newest wins per key; test key A then key B.
7. `install.sh:151` deletes only if `${DATA_DIR}/gencai/__init__.py` exists (else refuse); test with `GENCAI_DATA_DIR` = a temp folder holding a user file.
8. GPU test un-vacuated: `which` returns a fake `nvidia-smi` path.
macOS free RAM (`_free_ram` returns None on darwin): **accepted as a known gap** for 0.1.1 (no RAM suggestion is made, nothing wrong is written); goes into hw-live-1.

## Final ordered queue
1. perf-1 (running) → 2. **hw-fix-1** → 3. **publish-1a** (PyPI + Snap auto-publish, gencai-named .zip/.tar.gz/.deb/wheel, README Download section, no `exc-` assets) → 4. 0.1.1 acceptance debate → 5. release 0.1.1 → 6. vision-ai-1 (incl. reconcile ROADMAP P1-7) → 7. hw-live-1 (incl. E006 units message fix, macOS free RAM) → 8. llm-opt-1a → 9. publish-1b (.msi via WiX, .pkg, .rpm) → 10. llm-opt-1b.
Rejected: deepseek's release-after-hw-live (delays Murat's "publish when it's done" with no safety gain); separate rename-repo step (folded into D item 7).

## Brief edits (exact text)
**1-hw-live-1.md** — replace "refreshes hw.json" with: "writes a NEW `hw-<fingerprint>.json` in `$GENCAI_CACHE_DIR/hw/` (mode "x"); never rewrites hw.json; hw.json changes only by an explicit `gencai hw`."
Replace the ≤ 5 ms line with: "Per-run check: zero subprocesses and no import of `gencai.tune`/`gencai.hwprofile` on the run path; inputs only `os.sched_getaffinity`/`os.cpu_count`, `/proc/meminfo`, `/sys/class/drm` (Linux) or one cached value (other OS). A probe that fails is 'unknown', never 'changed'. Budget (provisional default): ≤ 5 ms median of 30 runs, excluding interpreter start, measured per OS and recorded as a SCORECARD row. Switch rule: if any OS median > 5 ms, cache the fingerprint in the cache dir with a 2 s TTL and re-measure."
Add to item 2: "Settings written by tune (`created_by` = tune) are tied to the fingerprint and stop applying when it changes. Only values in `user_keys()` cap live values."
**3-llm-opt-1.md** → split into `3a-llm-opt-1a.md` (real-time free local model choice; `gencai optimize` with verify gate; `tune --llm`; honest SCORECARD pass-rate row) and `3b-llm-opt-1b.md` (`tools/self_optimize.py`, history log, per-fingerprint cache reuse, 0.2 effects). Add to 1a:
"- Model discovery runs only for `optimize` and `tune --llm`, never on `gencai run`.
- Only pure functions (no `use python`, no I/O effects) are optimized or executed in golden runs.
- Models served through a local proxy to a cloud service (e.g. Ollama names ending `-cloud`; builder verifies naming in Ollama docs) are excluded, with a test.
- The chosen candidate is re-measured on fresh runs; only that number is shown or recorded.
- Sandbox limits are best effort per OS; the decision lists which limits each OS really enforces.
- **One model at a time (house rule 3, ruled in gov-1):** gencai keeps its own stdlib urllib client (D-017/D-018, no sharedlib import). Before loading a model it takes an exclusive `fcntl.flock` on `${SHAREDLIB_CACHE:-~/.cache/sharedlib}/ollama.turn` when that directory exists (POSIX; on Windows `msvcrt.locking` on the same path if present), waits at most `GENCAI_LLM_WAIT` s (default 60) then skips optimization with a clear message, and never loads a second model while another is listed in `/api/ps` — it uses the loaded one if it fits, otherwise waits for the turn. For end users without the file this is a no-op. Test with a held lock."
**publish-1-brief.md** → `publish-1a` / `publish-1b` per queue. Add to 1a: "sdist check names the exact `gencai-<ver>.tar.gz` and only sdist + wheel go to PyPI; `publish.yml` is triggered by `workflow_run` or explicit dispatch, not `on: release`; 'already uploaded → skip' compares SHA256; versionless asset names (or links to `/releases/latest`) are chosen so README links never break; snap smoke run imports `decimal`, `json`, `urllib`, `multiprocessing` (switch from `python3-minimal` if it fails)."
**2-vision-ai-1.md** — ratified; E006 fix moves to hw-live-1.

## D. 0.1.1 acceptance checklist (all required; the acceptance debate checks each)
1. `tools/run-tests.sh` rc=0 on Python 3.10 and 3.12; hw-fix-1 landed.
2. CI green on Linux, macOS, Windows **on the exact SHA to be tagged**.
3. Every speed word/number in README/SCORECARD has a dated row; `test_claims` green; D-050 carries "Approved by Murat".
4. Zero `exc`/`excession` names in release assets; `SHA256SUMS` matches every asset and the PyPI wheel.
5. Fresh-HOME install smoke on each OS (`install.sh`/`install.ps1`, wheel in clean venv, snap) runs `examples/hello.gai` and `gencai tune --no`; config dir unchanged.
6. TestPyPI dry run green.
7. Every public URL (install.sh `REPO`, README clone, pyproject Homepage) returns HTTP 200.
8. Team says "release" → fast-forward main to that SHA, tag it, run `tools/release.sh`. `release.sh` may not create a new commit at tag time.

## E. Process rules
1. Tests are judged only through `tools/run-tests.sh` (`set -euo pipefail`, log to file, print rc, exit rc); never through a pipe. Proof: run once on a deliberately failing test, must exit non-zero.
2. Every builder/debate starts under `setsid`, PGID in a pidfile; stop = `kill -TERM -- -PGID`, then `-KILL`; done only when `ps -g PGID` is empty.
3. Queue jobs start as `bash -n script && bash script`; "running" = pidfile + `kill -0 $PID`; no `pgrep -f`.
4. No project work in `/tmp` or `git stash` (shared across worktrees). Parked work = WIP commit on `parked/<name>`. Action now: move S-12/S-13 to `parked/s12-s13`.

## F. Claude Code's role
**Execution (no debate):** building a decided brief exactly as written; running tests, benchmarks, CI, read-only checks; fixing failing tests inside that scope; commits on step branches; process cleanup; moving parked work to a branch; running `release.sh` / `gh secret set` only after an acceptance ruling.
**Decision (debate first):** any push/merge to main, tag, release, publish; reverting a commit; changing queue order or a brief's scope; any target, number, tool or file in the public product not stated by Murat or a decision (drafts label such items "proposed for debate"); changing CLI, config/cache paths, asset names, error codes; waiving a check.

## Sharedlib (house rule 2)
Generic pieces — the stdlib Ollama client with turn-lock support, and benchmark statistics (median/p95, re-measure-the-winner) — get **copied** into sharedlib with tests when llm-opt-1a lands; gencai never imports sharedlib.

## Dissent (one line each)
- gemini: wanted ≤ 15 ms on Windows/macOS — rejected for now (no data); the per-OS row + switch rule covers it.
- deepseek: wanted hw-live-1 before the 0.1.1 release — rejected (outcome first).
- claude-code-2: wanted Murat's word as checklist item — kept implicitly: Murat has final say over any team "release".

# Brief: gov-1 — the team rules on decisions Claude Code made alone today (Murat's order, 2026-12-07)

## Owner's rule (fixed, not up for debate)
Murat: "from now on, every decision you make about gencai has to go through the debate team."
"I do my job, you do your job. No shortcuts, no assumptions."
Murat's OWN decisions are fixed constraints. Claude Code's decisions must be ruled on by the team.

## Setting
This is a REVIEW-ONLY debate in a separate copy (`~/swhouse/projects/excession-review`, branch main at 2e9e754).
The 0.1.1 build (perf-1) is running in the main folder; do NOT touch `~/swhouse/projects/excession`.
Do not edit files here except writing `debates/gov-1-decision.md`. No push, no release.

## Murat's own decisions today (fixed — use as constraints)
1. Name is **gencai** (final). 2. Install-time hw/sw check; never edit existing config files; ask before any change;
   gencai changes only its own settings. 3. Automatic store publishing for pip and Snap. 4. Windows, macOS and Linux
   downloads. 5. "Implement the latest version... publish when it's done." 6. gencai must be the best language for AI:
   fast, portable, user friendly, quantum ready. 7. gencai optimizes itself with a small LOCAL LLM, picked in real
   time (whatever free model fits the hardware available now). 8. Optimization must happen in real time because the
   user may change the hardware. 9. D-050 switch rule approved (>3x geomean → 0.1.1 target "≥2x faster than 0.1.0").

## Claude Code's decisions to rule on (each: ratify / amend / reverse, with reasons)
A. **Push of hw-tune-1 to GitHub main (2e9e754) without team review.** Claude Code checked: 115 tests pass locally,
   GitHub CI green, `curl | sh` install with no TTY changes nothing. Review the diff `git diff 99e113a 2e9e754`
   (gencai/tune.py, install.sh, install.ps1, tests/test_tune.py…). Keep, fix forward, or revert?
B. **The queue and its order** (Claude Code's choice): perf-1 (running) → publish-1 → release 0.1.1 → hw-live-1 →
   vision-ai-1 → llm-opt-1. Briefs in `debates/queued/`. Is the order right? Should anything merge, split, move?
C. **The wording/scope of each queued brief** (`debates/queued/*.md`): every item Claude Code added beyond Murat's
   words (e.g. ≤5 ms check target, Ollama-over-urllib, per-fingerprint caches, tools/self_optimize.py, the E006 units
   message fix, .msi via WiX, README Download section). Ratify or amend each brief.
D. **How 0.1.1 gets accepted and released** (Claude Code proposes): when perf-1 and publish-1 finish, a team review
   debate decides "release / send back"; only then Claude Code merges to main, pushes, and runs tools/release.sh.
   Define the acceptance checklist (tests, CI on all OSes, SCORECARD rows, no unmeasured claims, downloads present
   with gencai names, install test per OS).
E. **Process faults Claude Code caused today** — decide the rule that prevents each:
   - A shell `cmd | tail` hid a failing test exit code, so a red commit was made (later fixed before push).
   - Stopping `debating` left its builder `claude -p` running and editing files.
   - Queue scripts were launched without `chmod +x` and silently never ran; a `pgrep` pattern gave a false "running".
   - The set-aside S-12/S-13 test change lived in /tmp and in `git stash`.
F. **Claude Code's own role from now on:** list which actions count as "execution of a decided item" (no debate
   needed) vs "a decision" (debate needed).

## Output
Write `debates/gov-1-decision.md`: a table A–F with the ruling, reason, and any action Claude Code must take, plus
the final ordered queue and any brief edits as exact text. Decision mandate: no OPEN/pending items.
Credit stays: Murat A. Genc (@muratagenc), creator, owner and lead designer.

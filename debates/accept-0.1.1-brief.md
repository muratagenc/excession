# accept-0.1.1 brief (2026-12-14) — queue step 4 of gov-1: 0.1.1 acceptance debate

Owner: Murat A. Genc. Murat authorized the 0.1.1 release on 2026-12-07 ("implement the latest version... publish when
it's done"); this debate decides only whether THIS build meets the gov-1 checklist D, and says "release" or names
the exact items to fix.

## Fixed constraints (Murat's decisions, not re-debated)
- 2026-12-14: store publishing (PyPI, Snap Store, other stores) WAITS until Murat says Excession is ready. GitHub only.
  So checklist items that need store accounts are **N/A for 0.1.1**: the snap part of D5, D6 (TestPyPI dry run), and
  "the PyPI wheel" in D4. The wheel is still built and attached to the GitHub release and must match SHA256SUMS.
  The publish workflows must skip cleanly (notice, green) without PyPI/Snap secrets — verify that.
- D-050 approved by Murat (2026-12-07).

## Candidate
Branch rename-excession (= rc-0.1.1 on GitHub, SHA 51e71c7) = publish-1 + perf-1 + hw-fix-1 + rename-4 (D-054) + CI fixes, on top of origin/main 2e9e754. Version 0.1.1.

## Check every item of gov-1 checklist D (debates/gov-1-decision.md), with the command you ran and its result:
1. tools/run-tests.sh rc=0 on Python 3.10 and 3.12 (python3.10 / python3.12 if installed; say which were available).
2. CI green on Linux, macOS, Windows on the exact SHA to be tagged (Claude Code pushes the candidate to a branch
   `rc-0.1.1` so CI runs; it reports the run URLs and results in the brief follow-up).
3. Every speed word/number in README/SCORECARD has a dated row; test_claims green; D-050 says "Approved by Murat".
4. Zero gencai/.gai names in release assets (D-054); SHA256SUMS covers every asset.
5. Fresh-HOME install smoke (install.sh in a temp HOME; wheel in a clean venv) runs examples/hello.exc and
   `exc tune --no`; config dir unchanged. Other OS: from CI.
7. Every public URL (install.sh REPO, README clone, pyproject Homepage) returns HTTP 200.
8. On "release": fast-forward main to that SHA, tag v0.1.1, tools/release.sh (no new commit at tag time).
Also gov-1 E4: S-12/S-13 work moved from git stash to branch parked/s12-s13 (Claude Code does this; confirm).

## Output
debates/accept-0.1.1-decision.md: a table item -> PASS/FAIL/N/A with evidence, then exactly one of
"RELEASE <sha>" or "FIX: <list>" (decision mandate: no open items).

## Notes for this run (2026-12-14)
- Murat: "we have to publish a new version asap". Small team on purpose (Murat: reduce members if the team is slow).
- Not in 0.1.1: native back end / faster-than-C (native-1, separate branch, in progress). 0.1.1 docs must NOT claim
  faster than C. Excession is described as a compiled language whose native back end arrives in a later release.
- CI run for 51e71c7: see `gh run list -R muratagenc/excession --branch rc-0.1.1`.

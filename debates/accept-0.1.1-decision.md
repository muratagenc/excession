# accept-0.1.1 decision (2026-12-14, leader [opus]) — see D-055

Candidate examined: 51e71c7. Verdict on that SHA: **FIX** (fixes applied in the working tree on rename-excession).

| Item | Result | Evidence |
|---|---|---|
| D1 tests | PASS after fix | `tools/run-tests.sh` (python3.12): 180 ran, 0 skipped, rc=0. `python3.15 -m unittest discover -s tests -t .`: 180 OK. python3.10: **not available** on this machine (CI covers it). dpkg-deb present, so the `_exc` deb test ran. |
| D2 CI on exact SHA | FAIL for tagging 51e71c7 | tests.yml run 49459454418 on 51e71c7 = success (48 s), but release.yml never ran there and would fail (`dist/excession` never built). claude-code-1 must re-run tests.yml + release.yml workflow_dispatch on the fix SHA. |
| D3 claims | PASS after fix | SCORECARD line 3 corrected; D-050 has literal "Approved by Murat"; README no longer marks shipped 0.1.1 items as planned; no faster-than-C claim. test_claims green. |
| D4 names / SHA256SUMS | PASS after fix (wheel) | Wheel built with pip in a clean venv, unpacked, `grep -rIl -i -e gencai -e '\.gai\b'`: only METADATA line 36 = README history line (allowed). CHANGELOG 0.1.1 entry cleaned. Full asset set + SHA256SUMS: from the release.yml dry run. |
| D5 fresh-HOME smoke | PASS (wheel, Linux) | Clean venv + `HOME=/tmp/accw/home`: `exc examples/hello.exc` → "Hello from Excession 0.1!" rc 0; `exc tune --no` rc 0, "Nothing changed"; HOME gained only `.cache` (tip marker), no config dir. install.sh smoke and other OS: CI. Snap part N/A. |
| D6 TestPyPI | N/A | Owner decision 2026-12-14. |
| D7 URLs | PASS | `curl -s -o /dev/null -w '%{http_code}' -L`: https://github.com/muratagenc/excession (README clone + pyproject Homepage) → 200; https://raw.githubusercontent.com/muratagenc/excession/main/install.sh (install.sh REPO=muratagenc/excession) → 200. |
| D8 tag | after D2/D7 | fast-forward main to the fix SHA, tag v0.1.1, tools/release.sh. |
| E4 stash → parked/s12-s13 | PASS | `git show-ref`: refs/heads/parked/s12-s13 = 484a6e9; `git stash list` empty. |

## Outcome
FIX: (done) release.yml binary paths/`--package excession`/`_exc`; packaging.py `/usr/bin/exc` + `_exc`; Windows/macOS/Homebrew manifests use `exc`; CHANGELOG, README, INSTALL, install.sh/ps1, SCORECARD, D-050 wording.
Then RELEASE <fix SHA> once claude-code-1 reports green CI (tests.yml + release.yml workflow_dispatch) on that SHA.

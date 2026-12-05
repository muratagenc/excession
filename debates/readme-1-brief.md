README-1 — A BETTER README.md (Murat's order 2026-12-05: "ask the debate team to create a better readme.md for the
project"). Runs after Step 2 (effects/money/contracts) and IDE-1, so it can show what they shipped.

Read .debating.md (Decision mandate, Authorship) first, then the current README.md, VISION.md, ROADMAP.md, SCORECARD.md,
INSTALL.md, EDITORS.md (if IDE-1 created it), decisions.md, and the v0.1.0 release
(https://github.com/muratagenc/excession/releases/tag/v0.1.0: binaries for Linux/macOS/Windows x64+arm64, macOS .pkg,
.deb, wheel, sdist, SHA256SUMS). Debate briefly what a stranger needs, then the leader rewrites README.md this session.

## Step / Goal
The README is the project's front door: today 3 people have viewed the repo (one from LinkedIn), 0 stars. A developer,
a teacher, a hiring manager or a journalist landing on it must understand in 10 seconds what Excession is and why it is
different, try it in 60 seconds, and want to follow it. Rewrite README.md for that.

## 1. VISION item(s) served (D-035)
1 (learnability), 2 (readability: money/units/%), 3 (AI-native), 4 (safety) — as the reader's first impression.

## 2. Evidence or measured need (D-035)
GitHub traffic 2026-12-05: 12 views / 3 unique, 0 stars, 0 downloads of v0.1.0. The current README was written for
0.1 before the release, installers and Step 2 existed.

## 3. Requirements
1. Top: name, one-sentence pitch, badges (tests, release version from GitHub, license, Python), the authorship line
   (Murat A. Genc — creator, owner, lead designer; keep it exactly as prominent as now or more).
2. A 10-second showcase right under the pitch: one short Excession program next to the friendly error it gets
   (money/units mix-up or an effect error), copied from a REAL run of `./exc` in this repo — never invented output.
3. "Try it in 60 seconds": per-OS install (download from the release page, `.deb`, `pip install` of the wheel, or clone
   + `./exc` with plain Python 3.10+), then `exc run examples/hello.exc`. Every command must be one you actually ran.
4. "Why Excession" in plain words: exact money and units, errors written for humans with a fix, effects and contracts
   (only what is shipped; label planned things "planned" with the version), AI-native design. No speed claims (D-001);
   no adjectives a number doesn't back (SCORECARD rules).
5. What works today vs. what's next (short table with status labels from ROADMAP.md), a link to ROADMAP.md.
6. Editors: what exists today (from IDE-1/EDITORS.md) and what's coming.
7. "How it's built": the multi-company AI debate team with Murat deciding — keep links to TEAM.md, RULES.md, debates/,
   decisions.md (required since step 1). AI members are tools, not authors.
8. Contributing / feedback: how to open an issue, CONTRIBUTING.md, GOVERNANCE.md; license (Apache-2.0), TRADEMARKS.md.
9. Skimmable: short sections, a table of contents only if it helps, no wall of text; long details move to linked docs
   (INSTALL.md, SPEC.md, docs/ if needed) rather than being deleted.
10. Every code block that claims output is checked by a test (extend the existing README quick-start CI / golden tests
    so README examples can't rot).

## 4. Misuse error codes & fixes (D-012, D-035)
The showcase errors must be the real codes/messages (e.g. E040/E041/E042 or the new effect/contract codes).

## 5. Cognitive Dimensions note (D-035)
Lead with the smallest program that shows the difference; progressive disclosure from pitch -> showcase -> try it ->
details.

## 6. Out of scope ("not in this release", D-035)
A website/landing page (GitHub Pages comes with 0.2/0.4 per roadmap), logo design, translations, marketplace listings.

## 7. Shared library question (Rule 2, D-018)
Answer it (likely "no generic code in this step").

## 8. Acceptance checks
- `python3 -m unittest discover -s tests -t .` passes, including a test that every README command/output block is real.
- Quick-start CI workflow still runs the README commands verbatim.
- Authorship, links to TEAM.md/RULES.md/debates/decisions.md, license, and the release link present.

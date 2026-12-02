STEP 1a — Excession 0.1: THE FIRST WORKING VERSION (Murat's order). Installers come next, in step 1b.

Murat: "we need to provide the first working version of Excession so that people can believe in what we're doing".
Read .debating.md (incl. the Decision mandate), VISION.md, SPEC.md, decisions.md. The SPEC's 0.1 subset is the
contract; where SPEC is vague, decide and record it (no OPEN).

Success = a stranger clones github.com/muratagenc/excession and within 60 seconds, with only Python 3.10+ (no pip),
runs real programs and sees why this language is different. Debate only what's needed to build it well; then the
leader builds ALL of it this session:

1. Command: `./exc` launcher at the repo root (also `python3 -m excession`):
   `exc run FILE.exc`, `exc check FILE.exc` (errors without running), `exc explain E012` (long help for an error).
2. Language (0.1 subset from SPEC §8): let/var, Int (checked overflow E030), Float, Bool, Str (interpolation), lists,
   records (with named args `Point(x: 3.0, y: 4.0)`); narrow money/unit vertical slice (D-002/D-008): `$` USD money
   (Decimal, never float), `% of` percent operator, built-in unit literals (`shares`, `days`), single-statement trailing
   `if` (double trailing `if` -> E044); while, for-in with ranges; `fn` with bidirectional local type inference (D-036);
   `print "x"` command call (`print -x` -> E013); `use python "math"` interop.
   (Deferred to 0.2: phrase parameter labels `of..per`, `split`/`settle`, multi-currency FX, user `unit` types, E041-E043.)
3. Front end & checker: build ONE hand-written lossless front end (flat trivia-preserving token stream + AST with
   token-index spans, D-024 — so 0.2 `exc fmt` reuses it with no rewrite). Checker before running: inferred static
   types; money/unit mismatches (`$10 + 5 shares` -> E040) caught at check time.
4. Errors are the showcase: code, file:line:col, the source line with a caret, plain-English message using only
   words of the learner's level, a concrete fix as code, "did you mean" for typos (edit distance). Runtime errors
   show .exc lines (source maps), never generated Python or a Python traceback.
5. Compiles to Python and runs it. Standard library only.
6. examples/: hello.exc, money.exc (shows the dollars+shares error), fizzbuzz.exc, typo.exc (friendly error),
   trading_rule.exc (English-like rule with money/percent/units), interop.exc. Each has an expected-output file.
7. Tests (unittest): lexer, parser, checker, every example, and every ```excession + ```expect pair in SPEC.md as a
   golden test. All must pass: python3 -m unittest discover -s tests -t .
8. README.md rewritten for strangers: one-line pitch, 60-second quick start with REAL output pasted from actual
   runs (including a friendly error), what works in 0.1, what doesn't yet, roadmap, how the AI debate team builds
   it (debates/), license. No speed claims (D-001).
9. .github/workflows/tests.yml: run the tests on Python 3.10, 3.11, 3.12 on every push (the 3.10 job is the authoritative
   D-017 stdlib-only gate).
10. Update SPEC.md/decisions.md for anything decided while building; BOARD stories stay as they are.
11. README must keep the 'How it's built' section linking TEAM.md, RULES.md, debates/ and decisions.md. If a rule in .debating.md changes, update RULES.md to match.
12. Authorship: keep Murat A. Genc credited as creator/owner (README top + Author section, AUTHORS.md, NOTICE, __author__); new source files start with '# Copyright 2026 Murat A. Genc. Apache-2.0.'

FROM THE RESEARCH REPORT (reports/Designing a new language from scratch.md, Phase 0–1) — also build these now:
13. D-033 value semantics: lists and records behave as copies on every binding, argument pass, and return (deep copy in
    0.1 Python output). The 3 golden pairs are already in SPEC.md (`### D-033 value semantics golden examples`) — pass all 3.
14. Diagnostics data model (D-025, P1-2): one model (code, spans, message, fixes with applicability) rendered as
    text and as `exc check --format=json` (one object per line); tests over every seeded error (S-01..S-10, S-11, S-14).
15. Clean-machine quick start in CI (P1-4): a workflow that runs the README quick-start commands verbatim.
Murat wants 0.1 up and running ASAP: build 1–15 well; benchmarks (P1-5) and process-based `par for` (P1-6) are
scheduled in 0.1.1 (D-038) so 0.1 stays buildable in one session.

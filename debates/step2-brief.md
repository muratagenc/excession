STEP 2 — Excession 0.2 core: EFFECTS, FULL MONEY/UNITS, CONTRACTS (Murat's order 2026-12-05: "continue working on
Excession"; 0.1.0 was released on GitHub the same day). Board story #5.

Read .debating.md (Decision mandate, Authorship) first, then VISION.md, SPEC.md (§4 Effects, §5 Money and units),
SCORECARD.md (S-12, S-13, S-15), ROADMAP.md Phase 2 (P2-2, P2-4, P2-5), decisions.md. Where SPEC is vague, decide
and record it (no OPEN). Debate only what's needed to build it well; then the leader builds ALL of it this session.

## Step / Goal
Make the three ideas that set Excession apart real: a program says which outside effects it has and the checker
holds it to that; money and units are exact and can't be mixed by mistake; functions can state promises
(`requires`/`ensures`) that are checked when they run. Everything compiles to Python, standard library only.

## 1. VISION item(s) served (D-035)
VISION 2 (readability: money/units/%), 4 (safety), 14 (concurrency: effects feed `par` purity), 3 (AI: `AI` effect
reserved and typed; the `ask` call itself is P2-7, later).

## 2. Evidence or measured need (D-035)
- SCORECARD 0.2 row: S-12 (`$1.00 / 3` -> E042), S-13 (USD + EUR -> E041), S-15 (`3 share` -> E043) must pass.
- SPEC §4 and §5 define the semantics; 0.1 reserves `uses effect ensures requires` (E001) and has only the narrow
  money slice (E040, E044).
- SPEC §5 `split` invariants were prototyped (0 violations in 100 000 cases); now make them shipped and tested.

## 3. Proposed specification & golden tests (D-016, D-035)
A. Effects (P2-4, D-011): `fn f(...) -> T uses Network, Disk` . Effects `Network, Disk, Broker, AI, Random, Clock,
   Unknown`. Inferred at level 0; required on public level-1 signatures. Calling a function with an effect the caller
   doesn't declare (when the caller declares any) is a check-time error with a fix that adds the missing effect.
   Every Python interop call has `Unknown`. `exc check --effects FILE` prints each function's effects. Pure =
   no effects; this verdict must never be wrong (seed an adversarial suite: indirect calls, closures if any, interop,
   recursion, calls through records/lists). The verdict is what 0.1.1/0.3 `par` will rely on.
B. Money/units (P2-2, D-008, D-027): the full SPEC §5 table — `Money[CUR]` for more currencies (at least USD, EUR,
   GBP, JPY with their scales), `settle(x, half_even|half_up|down)`, `split x into n` (largest remainder, sign rule,
   invariants), `Ratio`, `Money per u` prices, `convert x to EUR at r` with a dated `Rate[USD->EUR]` (never implicit),
   user `unit` declarations, `Date`. Errors E041, E042, E043 with plain-English messages and compiling fixes.
   Property test: 10^5 random `split` cases, 0 invariant violations.
C. Contracts (P2-5): `requires COND` / `ensures COND` (with `result`) on `fn`; checked at run time; the failure
   message quotes the failing contract and the call's .exc line (never a Python traceback); a per-check switch
   (`exc run --no-contracts` or similar; decide) and the overhead number recorded in SCORECARD.
Each of A/B/C gets ```excession + ```expect golden pairs in SPEC.md, run as tests, plus an example in examples/
with expected output (e.g. examples/effects.exc, examples/invoice.exc using split/settle, examples/contracts.exc).

## 4. Misuse error codes & fixes (D-012, D-035)
E041 (currency mix; fix `convert x to B at rate`), E042 (Money / Int; fixes `split x into n` or
`settle(x / n as ratio, half_even)`), E043 (unknown unit word; "did you mean"), plus new codes you assign for:
missing effect, effect not allowed at level 1 without declaration, contract failure, bad contract (non-Bool).
Every new code: must_mention words, a fix that compiles, an `exc explain` entry, level-appropriate vocabulary,
and a row in the diagnostics JSON tests (D-025).

## 5. Cognitive Dimensions note (D-035)
Effects add viscosity (signatures to update) -> keep level 0 inferred and make the fix one copy-paste line.
Money rules prevent silent errors (error-proneness) at the cost of explicit `settle`/`convert` -> messages must
say why. Contracts read like English conditions; no new symbols.

## 6. Out of scope ("not in this release", D-035)
`AI` effect `ask` (P2-7), structured concurrency (P2-8), `exc fmt` (P2-1), phrase-label calls `buy 3 shares of SPY`
(P2-6, so E045/S-16 waits), Option/Result/match (P2-3), REPL/generics/modules (P2-9), the Pyodide playground (P2-12),
the A1 LLM-proxy row (P2-11). Live FX rates (rates are always given by the program). No speed claims (D-001).

## 7. Shared library question (Rule 2, D-018)
Answer it explicitly for the largest-remainder `split` and the money rounding helpers. (Excession never imports from
sharedlib — a generic module is copied outward with unit tests, D-017.)

## 8. Acceptance checks
- `python3 -m unittest discover -s tests -t .` passes on Python 3.10+ with no pip installs (the 0.1 88 tests stay
  green; new golden pairs, examples, error-code and property tests added).
- S-12, S-13, S-15 pass code + must_mention + fix_compiles + vocab_ok in the scorecard test.
- README "what works" updated with REAL output pasted from runs (one effect error, one money error, one contract
  failure). SPEC, SCORECARD (contract overhead), decisions.md, ROADMAP status (P2-2/P2-4/P2-5) updated.
- Authorship unchanged (Murat A. Genc creator/owner; new files start with the copyright line).

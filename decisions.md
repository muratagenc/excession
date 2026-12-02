# Excession decisions (newest at the bottom)

Format: ## D-NNN YYYY-MM-DD short title / Decision / Why / Dissent / Status
All entries below: Step 0, decided by [opus] after debate round 1; Murat has final say.

## D-001 2026-12-02 0.1 compiles to Python; no speed claim before 0.3
Decision: Keep the roadmap. 0.1 emits Python. Its speed is reported as a measured ratio vs CPython with all checks on (budget ≤1.5× geomean, no task >3×).
Why: Python output gives the ecosystem on day one. Checked Int overflow, `Any` checks and unit checks all add cost, so a ≤1.05× target would be broken by construction.
Dissent: sonnet proposed ≤1.05×. Rejected (claude-code-1's overhead argument).
Status: accepted.

## D-002 One canonical syntax; no free English
Decision: One form per construct, no synonyms, `exc fmt` rewrites code to the canonical form. VISION's `buy 3 shares of SPY if ...` becomes `if ... / buy SPY, 3 shares`. Readability comes from literals (`$`, `%`, `3 shares`, `200 days`), not from word order.
Why: Free English word order is the AppleScript/COBOL trap: it can be parsed more than one way, and that makes error messages vague (sonnet).
Dissent: This departs from the wording of VISION.md item 2. **Needs Murat's confirmation.**
Status: accepted, pending Murat.

## D-003 `print "hello"` via a statement-level command call
Decision: `IDENT arg, ...` at the start of a statement is a call only if the next token cannot continue a binary expression. `print -x` gives E013 with the fix `print(-x)`.
Why: Meets VISION's learnability goal while keeping the grammar unambiguous (gemini raised the clash).
Dissent: gemini preferred plain `print("hello")`. Kept the command call because VISION names it explicitly. The rule is narrow and has seeded error S-08.
Status: accepted.

## D-004 Names need `let`/`var`; conditions must be Bool; no block colon; tabs are an error
Decision: See SPEC §2.
Why: Each rule removes a silent Python bug class (typo creates a new variable; truthiness). Dropping the colon removes a syntax-error class. That part is a hypothesis, measured with S-01.
Dissent: none recorded.
Status: accepted.

## D-005 `%` is only for percent; `mod` and `div` are words
Decision: `5% of x` is percent. Modulo is `mod`, floor division is `div`.
Why: [opus] found that `%` cannot be both the percent suffix and modulo without ambiguity (`5% of $x` vs `a % b`).
Dissent: none yet. Python users will type `%` out of habit, so E-code it with a fix.
Status: accepted.

## D-006 No null
Decision: 0.1 has no null value; a failed lookup is a runtime error. `Option` + `match` come in 0.2.
Why: Keeps 0.1 small and meets VISION's safety goal.
Status: accepted.

## D-007 The spec owns the semantics: Int64 with checked overflow, Float64, `/` gives a Float
Decision: SPEC §3. Every golden test must pass on both the Python backend and the C backend.
Why: claude-code-2. Python's unbounded ints and banker's `round` would otherwise leak into 0.3 C. Verified: `round(2.5)` → 2 on CPython 3.12.
Dissent: chatgpt. This is a semantic commitment with a run-time cost in Python. Accepted; the cost is reported through the per-check switch.
Status: accepted.

## D-008 Money algebra and split
Decision: SPEC §5 table. Exact decimal128 arithmetic, settled only explicitly or for display. `Money / Int` is an error with fixes `split` or `settle`. `Money/Money` gives a Ratio. `Money/Qty` gives a price. FX conversion only with an explicit dated rate. `split`: largest remainder, n>0, sign follows x, remainder goes to the first parts.
Why: sonnet/haiku (no floats; `Decimal(1)/3*3` = 0.999…, verified), gemini (division needs more than split), kimi (edge cases). Split invariants checked: 0 violations in 100 000 random cases.
Dissent: claude-code-1 wanted all money division to be an error. Narrowed per gemini.
Status: accepted, implemented in 0.2.

## D-009 Level 0 is inferred static typing; interop values are `Any` with first-order checks
Decision: No dynamic duck-typed level. `Any` exists only at the Python boundary and is checked on first concrete use.
Why: gemini (Takikawa 2016 overheads). Reversible, because no code depends on it yet.
Dissent: kimi/chatgpt: the gradual strategy should stay OPEN. Partly accepted: the cost is measured in L2 before 0.3 commits to it.
Status: accepted for 0.1; reviewed at 0.3.

## D-010 Memory model for the "owned" level: OPEN
Decision: Not decided. Candidates are Perceus RC, copy at the boundary, and borrowing.
Why: kimi: RC does not give bounded pauses (cascading frees, cycles). No measurements yet (L4).
Dissent: gemini wanted to commit to Perceus now. Rejected until L4 data exists.
Status: open; evidence owner: gemini + kimi (L4 design).

## D-011 Effects in 0.2; keywords reserved in 0.1
Decision: Reserve `uses effect owned unsafe ensures requires mode match type` (E001). Interop calls get effect `Unknown`. Effects are a static guarantee only.
Why: claude-code-2 (later releases must not break user code), sonnet (Python cannot enforce effects at run time).
Status: accepted.

## D-012 Error style: code, location, fix as code, vocabulary limited by level; AI fixes never applied silently
Decision: SPEC §7.
Why: claude-code-2 (Marceau 2011 language levels), sonnet (AI fixes shown as a diff).
Dissent: claude-code-2's "evidence says friendlier errors don't work" was overstated. gemini cited Becker 2019 (mixed evidence). Recorded as a hypothesis, not a result.
Status: accepted.

## D-013 Interop: `use python` in 0.1, C in 0.3; source maps required in 0.1
Why: sonnet. Tracebacks must show `.exc` lines.
Status: accepted.

## D-014 Scorecard method
Decision: CLBG tasks plus idiomatic baselines plus Excession tasks L1–L4. Kalibera & Jones protocol. Per-task ratios first; one task >2× worse blocks a release. Human study marked not measurable; LLM proxy labelled. Power uses n≈63(1−ρ) for paired designs, with counterbalancing.
Why: claude-code-2, gemini, chatgpt, haiku, kimi (kimi corrected the paired-n claim; [opus] re-derived it: σ_d² = 2σ²(1−ρ)).
Status: accepted.

## D-015 Traps explicitly rejected
Decision: No multiple dispatch (Julia), no Prolog unification, no synonyms or free English, no truthiness, no implicit numeric/currency conversion, no user operator overloading or macros in 0.x.
Why: gemini (kitchen-sink/PL-I trap). Multiple dispatch breaks local errors and separate compilation.
Dissent: VISION lists Julia dispatch and SQL/Prolog as borrowed ideas. **Needs Murat's confirmation.**
Status: accepted, pending Murat.

## D-016 Executable docs and a Step-0 acceptance checklist (not quotas)
Decision: Use `excession`/`expect` pairs and `seeded` records (claude-code-1). `tests/test_docs.py` checks the shape: every excession block is paired, ≥10 examples for 0.1, 10 seeded errors with all fields, and every D-entry has Decision/Why/Status.
Why: kimi: a `grep -c` quota can be gamed. The test checks completeness of structure instead.
Status: accepted.

## D-017 The toolchain is stdlib-only; scaffold imports of sharedlib conflict
Decision: Compiler modules (`excession/` apart from the `proj` CLI wrapper) use only the standard library. The `proj`-generated `excession/__main__.py` imports sharedlib (logs, locks, files, llmjson). .debating.md forbids that, while house rule 4 creates it. Until Murat decides, it stays untouched (Step 0 is docs only).
Why: claude-code-1 found it. The two rule sources contradict each other.
Status: **needs Murat**.

## D-018 Rule 2 (shared library)
Decision: Candidates for sharedlib: `money` (decimal Money, settle, split by largest remainder; tradebot2 needs the same) and `benchstats` (bootstrap CI, geomean, Kalibera–Jones run plan). Not Excession-specific, so they belong in sharedlib, each with tests. Build them when 0.2/0.3 needs them. Builders may only edit this project, so this is a proposal to Murat. The Excession compiler itself (parser, checker) stays project-specific.
Status: proposed.

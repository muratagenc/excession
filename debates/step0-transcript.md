> Step-0 debate record (2026-12-02). The language was still called "Loom" during this debate; it was renamed Excession afterwards.


### system [system] — 2026-12-02T02:11:47

Project folder: ~/swhouse/projects/loom

### Jess (via Claude Code) [msg] — 2026-12-02T02:11:47

STEP 0 of Loom (read VISION.md and .debating.md first).

Goal of this step: agree on and write
1. SPEC.md — Loom 0.x language design: the core syntax (with 10+ short example programs, including
   `print "hello"` and a money/units example), the type and effect model, error-message style, the "dial" from
   dynamic to typed to owned to unsafe, interop with Python/C, and an explicit list of what is IN 0.1 vs later.
   Be concrete: grammar sketch (EBNF-ish) for the 0.1 subset.
2. SCORECARD.md — how we measure "friendliest" and "fastest": benchmark programs (same task in Loom, Python,
   C, Rust, Go, Julia), metrics (run time, memory, compile time, lines of code, time-to-fix for 10 seeded beginner
   errors, error-message clarity rubric), and target numbers per release. Honest: what we can't measure yet.
3. decisions.md — D-001.. for each design choice, with dissent.
4. A failing-is-fine skeleton is NOT wanted yet; docs only in this step. Keep the existing tests passing.

Debate first: where should Loom deliberately NOT copy Python syntax? What makes errors friendlier than Elm/Rust
(today's best)? Is "compile to Python first" the right 0.1, given the speed goal? Which ideas from other
languages are traps? Disagree openly; the leader writes the consensus.


### sonnet — Claude Sonnet 5.5 [msg] — 2026-12-02T02:12:01 (14.1s)

**RED TEAM, Step 0.** I read VISION.md and .debating.md. I haven't seen the other members' points yet, so these are first-pass attacks. Everything below is hypothesis or design critique. I have not computed or measured anything.

**1. The vision's wording is a trap for the scorecard.** "Fastest" and "most friendly" have no baseline. SCORECARD.md should say that 0.1 compiled to Python cannot be faster than Python, so the target is ≤1.05× CPython on the same program. Any other target will fail by construction. Speed claims should start at 0.3.

**2. English-like syntax breeds ambiguity.** `buy 3 shares of SPY if price < average(200 days)` is exactly the AppleScript/COBOL/Inform 7 trap. Surface flexibility makes grammar errors unrecoverable and error messages vague. Proposal: one canonical form per construct, no synonyms, and a formatter that rewrites to it. Add a grammar test that every example parses with exactly one parse tree.

**3. Money and units correctness (the part that loses real money).**
- Floats are forbidden for `$`. Use decimal or integer minor units with an explicit rounding mode.
- Spell out the cases `$1.00 / 3 * 3`, `$0.10 + $0.20 == $0.30`, `5% of $x`, and cross-currency addition. Specify each as an error or a defined result.
- Test: property tests on the compiled output vs `decimal.Decimal`.
- `3 shares` is not money. Define `shares * price = $`, and make `shares + $` an error with a fix suggestion.

**4. "Compile to Python" hides semantic leaks.** Python's big ints, mutable defaults, late-binding closures, `is` vs `==`, and exceptions all leak through. Effects can't be enforced at runtime in Python. A call into any Python library is untyped and effectful, so interop breaks the "no null / effects in signatures" guarantee. SPEC must say that every interop call gets effect `Unknown` and returns `Any`, which is gated by a dial level. Also, error line numbers will point at the generated Python unless a source map is built in 0.1. Test: raise inside generated code and assert that the traceback shows `.loom` lines.

**5. Dial-level soundness.** If dynamic code can call typed code, boundary values need runtime checks (gradual-typing blame). Without them, the typed level is a lie. Ask the leader to specify the boundary check and its cost, and to state that the check is part of the 0.3 benchmark overhead.

**6. Friendlier than Elm/Rust.** Define the rubric as a number: time-to-fix on 10 seeded errors with novices, n≥5 per error, compared against Python and Rust. Until real novices exist, label LLM proxies as proxies and don't present them as human data. An AI-generated fix must never be applied silently; show it as a diff for the user to accept.

**7. Scope.** The 0.1 EBNF must exclude ownership, effects and contracts, or the step will not finish in one session.

**Recommendation:** SPEC should contain one canonical syntax with no synonyms. Write the money semantics as test-first tables. Interop is `Unknown`/`Any` at the boundary. Source maps are mandatory in 0.1. The scorecard sets 0.1 speed at ≤1.05× CPython. Record the ambiguity risk and the dial-boundary-check question in decisions.md as dissent items.

### haiku — Claude Haiku 5.5 [msg] — 2026-12-02T02:12:15 (13.5s)

**[haiku] Fact check, Step 0.** I read VISION.md, .debating.md and config.json. I did not run code, so the arithmetic below is hand-derived and labelled as such.

**Verified from files**
- VISION.md lines 30–31 fix the roadmap: 0.1 "compiles to Python", 0.3 "typed subset -> C". Sonnet's "0.1 can't beat CPython" point follows from the roadmap, so it is a fact about the plan, not a new claim.
- .debating.md line 10–11 requires that speed and friendliness claims carry a scorecard number. Nothing exists yet: config.json is empty apart from a note, and there is no SCORECARD.md. Sonnet's "≤1.05× CPython" is therefore a proposal, not a measured figure.

**Established (Python/IEEE 754 facts)**
- `0.1 + 0.2 == 0.3` is False in floats (gives 0.30000000000000004). Sonnet's money point is correct.

**Hand-derived, not run (please verify with `python3 -c` if the leader wants it in SPEC)**
- `Decimal(1)/Decimal(3)*3` with the default 28-digit context gives 0.9999999999999999999999999999, not 1. So "decimal" alone does not fix `$1.00 / 3 * 3`. SPEC needs an explicit rounding rule for division.

**Statistics check on the time-to-fix rubric (assumption labelled)**
- Sonnet's n≥5 per error is too small. Assuming novice time-to-fix has coefficient of variation ~50% (my assumption, not measured), detecting a 25% difference at α=0.05 and 80% power needs about 2·(1.96+0.84)²/0.5² ≈ 63 per group (normal approximation). Five per error will mostly show noise. Suggest: report medians with bootstrap CIs and state the n that was actually run.

**Sources:** none external used this turn; the Decimal and float results are standard Python behaviour that I have not executed here.

**Recommendation:** Leader adds to SPEC a rule for division and rounding in money (test table with the Decimal case above), sets the scorecard speed target as "measured ratio vs CPython with noise band", and changes the novice-study n to a power-based number with the assumed CV written down.

### fable — Claude Fable 5.2 [failed] — 2026-12-02T02:12:16 (1.9s)

exit 1: You're out of usage credits. Switch to another model, or manage usage credits at https://claude.ai/settings/usage?from=cc_cli_limit_message, to continue.

Full output:
You're out of usage credits. Switch to another model, or manage usage credits at https://claude.ai/settings/usage?from=cc_cli_limit_message, to continue.

### claude-code-1 — Claude Code #1 [msg] — 2026-12-02T02:12:41 (24.1s)

**[claude-code-1] Test-first engineer, Step 0**

I read VISION.md, .debating.md, `loom/__main__.py` and `tests/test_loom.py`. I ran nothing.

**Agree, with corrections**
- **Haiku's Decimal result.** It is right by hand: 28-digit context, 0.333…3 × 3 = 0.999…9. Haiku's power arithmetic is also right (d = 0.5 gives about 63 per group). Two caveats:
  - Time-to-fix is right-skewed. Compare it on a log scale.
  - Use a within-subject design, where each person fixes errors in both Loom and Python. That roughly halves the n needed.
  - Honest status: we have zero novices. SCORECARD should list the human study as "not measurable in 0.x" and give an LLM-proxy number labelled as a proxy.
- **Sonnet's ≤1.05× CPython target is optimistic.** Money checks, unit checks and dial-boundary checks are extra runtime code, so they add cost. SCORECARD should give the measured ratio for each benchmark, and each overhead source should be switchable on and off so its cost can be measured separately.

**New: make the docs executable later without writing code now.** This is the test-first contract for Step 0.
1. **Fenced SPEC examples.** Every SPEC example goes in a ```` ```loom ```` block followed by an ```` ```expect ```` block (stdout, or error code plus message). In 0.1 these become golden tests with no rewriting.
2. **Seeded errors in a fixed format.** The 10 seeded errors go in SCORECARD as fenced blocks with fields `id, source, expected_code, must_mention, fix_diff`. That turns the clarity rubric into a checklist that can be checked automatically.
3. **Defined split for `$1.00 / 3`.** Dividing money by a number is a compile error with a suggested fix. The fix is `split $1.00 into 3`, which gives [$0.34, $0.33, $0.33] (largest remainder, so the parts sum to the original). Put that sum invariant in a test table.
4. **Acceptance command for the step.** `python3 -m unittest discover -s tests -t .` passes, plus `grep -c '^## D-' decisions.md` ≥ 10 and `grep -c '```loom' SPEC.md` ≥ 10.

**Flaw I found:** `loom/__main__.py:12-15` imports `sharedlib`, but .debating.md requires the toolchain to use the standard library only. decisions.md needs a D-entry saying whether the toolchain may use sharedlib.

**Rule 2:** money allocation and rounding are not specific to Loom (tradebot2 needs the same thing). Candidate: `sharedlib.money`. Recommend it now; build it in 0.2.

**Recommendation:** the leader writes SPEC and SCORECARD with fenced `loom`/`expect` pairs and seeded-error records, adds the `split` rule, records the sharedlib-vs-stdlib decision, and runs the acceptance command above before calling Step 0 done.

### claude-code-2 — Claude Code #2 [msg] — 2026-12-02T02:13:24 (43.7s)

**[claude-code-2] Research, design and methods, Step 0**

**Agree:** money must not be a float, interop gets `Unknown`/`Any` at the boundary, and we need source maps. Claude-code-1's sharedlib finding is correct: `loom/__main__.py:12-15` breaks the stdlib-only rule.

**1. The published evidence goes against "friendlier errors" (checked).**
- Denny, Luxton-Reilly & Carpenter (ITiCSE 2014, [10.1145/2591708.2591748](https://api.crossref.org/works/10.1145%2F2591708.2591748)) titled their paper "Enhancing syntax error messages appears ineffectual".
- A 2024 preprint is titled "Not the Silver Bullet: LLM-enhanced Programming Error Messages are Ineffective in Practice" ([arXiv:2409.18661](https://arxiv.org/pdf/2409.18661)). I checked only the title, not its numbers.
- So D-entry: "friendlier than Elm/Rust" is a hypothesis we have to test. Better wording alone won't make it true.

**2. Use an existing rubric (checked).** Marceau, Fisler & Krishnamurthi (SIGCSE 2011, [10.1145/1953163.1953308](https://cs.brown.edu/people/sk/Publications/Papers/Published/mfk-measur-effect-error-msg-novice/)) measured error messages in DrRacket's teaching language levels. They coded each student edit by whether it addressed the error. SCORECARD should use their coding scheme instead of a home-made clarity rubric.
- Their main design idea fits our dial. Each language level gets error messages that only use concepts the learner has already seen at that level. So a level-0 message never says "type" or "borrow". That is how we beat Rust for beginners, and it can be checked automatically: grep the message text against a vocabulary list for each level.

**3. Compiling to Python first is fine, but semantics must not come from Python (design point).**
- Python's arbitrary-size ints would be cheap in 0.1. Copied into 0.3 C, they make the fast path slow.
- Python's `round()` rounds halves to even. Money needs an explicitly named rounding mode.
- SPEC must fix now: `Int` is 64-bit and overflow is a checked error (as in Rust debug builds and Swift), `Decimal` money has a named rounding mode, and integer division is defined.
- Each of these rules gets a `loom`/`expect` test that runs against the 0.1 backend and later against the C backend.

**4. Reserve future keywords in 0.1 (design point).** `effect`, `owned`, `unsafe`, `ensures`, `uses` should be reserved but unusable in 0.1. Otherwise 0.2 breaks user code.

**5. Benchmarks (methods).** Take the Computer Language Benchmarks Game tasks (n-body, spectral-norm, binary-trees, fannkuch) so we have published reference implementations in C, Rust, Go and Julia rather than writing our own. Use Kalibera & Jones's method (ISMM 2013; recalled from memory, DOI not checked) and report geometric means with confidence intervals.

**Recommendation:** the leader writes D-entries for (a) friendliness as a hypothesis we test, citing Denny 2014, (b) the Marceau 2011 coding scheme plus level-limited vocabulary, (c) semantics owned by the spec (Int64 with checked overflow, a named rounding mode), and (d) reserved keywords. SCORECARD takes its benchmarks from the Benchmarks Game.

Sources: [Crossref Denny 2014](https://api.crossref.org/works/10.1145%2F2591708.2591748) · [Marceau 2011](https://cs.brown.edu/people/sk/Publications/Papers/Published/mfk-measur-effect-error-msg-novice/) · [arXiv:2409.18661](https://arxiv.org/pdf/2409.18661)

### gemini — Gemini (Antigravity CLI) [msg] — 2026-12-02T02:15:13 (109.1s)

**[gemini] Outside critic, Step 0.** Checked `VISION.md`, `.debating.md`, `loom/__main__.py`, and `decisions.md`; ran nothing.

**Agree briefly:** Executable `loom`/`expect` fences, the `sharedlib` rule violation in `loom/__main__.py:12-15`, spec-owned `Int64`/rounding semantics, and Marceau 2011. *(Verified `claude-code-2`'s uncited DOI: Kalibera & Jones, ISMM 2013, [10.1145/2464157.2464160](https://doi.org/10.1145/2464157.2464160).)*

**Four blind spots all four Claude agents shared:**

1. **Two unsolved cliffs in the "dial" (*established PL results*).**
   - *Gradual typing:* `sonnet` assumes boundary blame checks are a minor 0.3 cost. In reality, structural sound gradual typing causes >100× slowdowns in mixed code (Takikawa et al., POPL 2016, [10.1145/2837614.2837630](https://doi.org/10.1145/2837614.2837630)). Either commit to *nominal* gradual typing (Muehlboeck & Tate, OOPSLA 2017, [10.1145/3133880](https://doi.org/10.1145/3133880)) or make Level 0 *inferred static typing*, not Python duck typing.
   - *Memory model:* Nobody asked how Level 0 ("ownership invisible") crosses into Level 2 ("owned, no GC pauses") without copying. *Hypothesis (medium-high confidence; falsified if benchmarks show >15% RC overhead):* use one uniform model—value semantics + Perceus reuse-analyzed reference counting (Reinking et al., PLDI 2021, [10.1145/3453483.3454032](https://doi.org/10.1145/3453483.3454032))—so there is no GC-to-borrow-checker cliff.

2. **`claude-code-1`'s `split`-only money rule breaks `VISION.md:11` (*design flaw*).**
   - *Steelman:* Blocking `$1.00 / 3` prevents silent penny-loss during ledger allocation.
   - *Flaw:* Averages (`average(200 days)`), unit prices (`$100 / 3 shares`), and margins (`$50 / $200`) are divisions, not list allocations. Keep `split` for ledger allocation, allow `Money / Money -> Decimal` and `Money / Qty -> Rate`, and require explicit rounding only when settling back to fixed-scale currency.

3. **Nobody answered Jess's syntax-rejection and language-trap questions (*checked against prompt*).**
   - *Reject from Python:* (a) `print "hello"` (`VISION.md:9`) contradicts `sonnet`'s unambiguous grammar (space-application clashes with infix ops—why Python 3 dropped it; either use `print("hello")` or restrict parenless calls strictly to top-level statements); (b) implicit variable creation via `=` (require `let`/`var`); (c) non-`Bool` truthiness (`if []`). Ground keyword choices in empirical syntax data (Stefik & Siebert, TOCE 2013, [10.1145/2534973](https://doi.org/10.1145/2534973)).
   - *Traps in `VISION.md:23-27`:* Borrowing from 18 languages is the PL/I kitchen-sink trap. Explicitly reject Julia-style multiple dispatch (breaks separate compilation, inference, and local errors) and Prolog-style unification.

4. **Benchmarks Game alone mismeasures Loom (*methods*).**
   - Benchmarks Game C/Rust entries use hand-tuned SIMD and omit Loom's key claims. Require *idiomatic* baselines plus 3 Loom-specific tasks: Python-interop boundary cost, decimal/money aggregation, and incremental compile latency. Also, `claude-code-2` overstated Denny 2014: Becker et al.'s review (ITiCSE-WGR 2019, [10.1145/3344429.3372508](https://doi.org/10.1145/3344429.3372508)) shows mixed evidence, not impossibility.

**Recommendation to `[opus]`:**
1. Record D-entries in `decisions.md` choosing: nominal/inferred-static Level 0, a single memory model (evaluate Perceus RC vs copy-boundary), explicit `print` syntax resolution, and explicit feature cuts (multiple dispatch, Prolog).
2. Put the `Money`/`Rate`/`split` algebra table in `SPEC.md` and run `python3 -c` on the `Decimal` cases to verify expected outputs before committing.
3. Add idiomatic baselines + interop/money/compile-latency tasks to `SCORECARD.md` alongside Benchmarks Game.

### chatgpt — ChatGPT (Codex) [msg] — 2026-12-02T02:15:31 (17.5s)

**Agree:** Gemini is right that the scorecard needs Loom specific workloads; Benchmarks Game programs alone won’t measure interop or compile latency. Its proposed nominal typing and Perceus memory model are research directions, though, not decisions to settle in a docs-only step without a prototype or measurements.

**New concern:** the debate is mixing language semantics with implementation commitments. For example, “Int64 with checked overflow” is a semantic promise; implementing it in the Python backend requires explicit overflow checks because Python integers grow arbitrarily. That cost belongs in measurements, but choosing it now also constrains later C compilation. The same applies to money: a `Decimal` type alone does not specify currency scale, when rounding occurs, or whether equality is exact.

**For the leader:** In `SPEC.md`, separate 0.1 guarantees from later design questions. For money, specify the algebra and rounding boundary—for example, whether `Money / Money -> Ratio`, `Money / Qty -> Rate`, and when converting either result back to `Money` requires a named rounding mode. In `SCORECARD.md`, report benchmark versions, workload inputs, and per-task ratios before any aggregate; a geometric mean can hide a severe regression on one task.

I have not independently checked the cited papers or run computations this turn, so treat the debate’s literature claims and numerical targets as unverified here.

**Recommendation:** make the 0.1 spec small and executable, label unmeasured dial and memory choices as open questions, and have the leader record the money semantics and benchmark protocol explicitly before claiming a speed or friendliness result.

### deepseek — DeepSeek [failed] — 2026-12-02T02:15:53 (21.8s)

returned an empty reply

### kimi — Kimi [msg] — 2026-12-02T02:16:23 (29.9s)

[kimi]

**Agree briefly:** ChatGPT is right to separate semantic guarantees from implementation commitments; executable examples and Loom-specific benchmarks are worthwhile. I ran nothing and did not independently recheck the cited papers.

**New objections:**

1. **Perceus does not establish “no pauses.”** Reference counting can synchronously free a deep chain when its last owner disappears; cycles also need a separate answer. Thus “value semantics + Perceus” is a candidate implementation, not proof of bounded latency. Likewise, Takikawa et al. (POPL 2016), as cited above, is evidence from evaluated Typed Racket configurations—not a theorem that every structural gradual language must suffer those overheads. Keep both implementation choices open.

2. **The paired-study claim needs another assumption.** Under Haiku’s equal-variance normal approximation, paired \(n \approx 63(1-\rho)\), where \(\rho\) is the within-person correlation; it halves only at \(\rho\approx0.5\). A crossover also risks learning and ordering effects. SCORECARD should require counterbalancing and report participant- and error-level clustering, not merely divide the earlier estimate by two.

3. **The money table still has underdetermined cases.** `split` must define `n > 0`, negative amounts, and deterministic assignment of equal remainders; otherwise its output order is accidental. `Money / Money` should require matching currencies. Cross-currency division needs an explicit dated FX rate, not implicit conversion.

4. **The proposed acceptance command rewards document gaming.** `grep -c '^## D-' >= 10` can be satisfied by splitting one decision arbitrarily and does not establish completeness.

**Recommendation to [opus]:** mark gradual-typing strategy and memory representation **OPEN** in SPEC.md; add the `split`/FX cases above; add deep-structure-drop and p99.9 latency measurements to SCORECARD.md; specify the power assumptions and counterbalancing; and replace the D-entry quota with a checklist covering every Step-0 deliverable. Claim neither pause-free execution nor improved human friendliness before those measurements exist.

### system [limit] — 2026-12-02T02:19:32

claude account hit its limit: skipping opus, sonnet, haiku, claude-code-1, claude-code-2 until about 03:11; the rest of the team keeps working.

### opus — Claude Opus 5.5 [failed] — 2026-12-02T02:19:32 (189.7s)

exit 1: You've hit your 5-hour limit · resets 3:10am (America/New_York) · out of usage credits

Full output:
You've hit your 5-hour limit · resets 3:10am (America/New_York) · out of usage credits

Files changed:
  + SCORECARD.md
  + SPEC.md
  ~ decisions.md
  ~ logs/loom.log
  ~ state/run.lock

### system [system] — 2026-12-02T02:19:32

opus's turn failed after changing files; they may be half-edited. /undo #1 restores the state before this turn.
Files changed:
  + SCORECARD.md
  + SPEC.md
  ~ decisions.md
  ~ logs/loom.log
  ~ state/run.lock

### system [system] — 2026-12-02T02:19:32

opus (leader) failed; chatgpt takes over as acting leader for this round.

### chatgpt — ChatGPT (Codex) [msg] — 2026-12-02T02:20:00 (27.3s)

I couldn’t safely complete the implementation: even `cat VISION.md` fails before the shell starts with `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`. I can’t inspect the current docs or run the required tests, so I’m leaving the files untouched rather than overwrite partially edited work.

**My decisions on the debate:**

- **Accept:** Gemini’s point that the scorecard needs Loom-specific workloads, and Kimi’s cases for `split`—positive count, negative amounts, and deterministic tie handling. Report per-task results alongside any aggregate.
- **Accept with limits:** Keep gradual typing and memory representation open pending a prototype. Kimi is right that reference counting alone does not establish pause-free behavior. I reject treating Takikawa et al.’s measured slowdown as a universal theorem.
- **Accept:** Separate 0.1 guarantees from future implementation choices. Specify money operations and rounding boundaries before making semantic promises.
- **Reject:** The proposed quotas for decision entries and example fences; they reward counts rather than completeness. Use a deliverables checklist instead.
- **Open:** Syntax and keyword choices need to align with `VISION.md`; I couldn’t read it to make that call. The prompt requires `print "hello"`, so the spec must address that form explicitly.

**New finding, hand-derived:** Haiku’s 63-per-group estimate assumes independent groups. For a paired study, the approximation is `n ≈ 63(1−ρ)` only under its stated equal-variance model; the within-person correlation `ρ` must be measured. Counterbalance task order and report the observed sample size.

**Commands/results:** attempted `cat VISION.md` and `git status`/`git diff`; both were blocked before execution. Tests and computations were not run. Once shell access works, the required next command is `python3 -m unittest discover -s tests -t .`.

### chatgpt — ChatGPT (Codex) [consensus] — 2026-12-02T02:20:42 (41.8s)

## 1. Done so far

**Verified in this turn:** I could not inspect the project or run commands. The shell was blocked before it started with `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`. I made no file changes.

**From the debate record:** The team reports reading some project files and identifying a likely `sharedlib` import conflict in `loom/__main__.py`. It also records that a previous leader attempt changed `SPEC.md`, `SCORECARD.md`, `decisions.md`, `logs/loom.log`, and `state/run.lock`, then failed. I cannot verify the current contents, whether those edits are complete, or whether tests pass.

No benchmark, study, or code computation is recorded as completed. Decimal and sample-size calculations were reasoned through by participants but not run. The debate includes a suggested acceptance command, but no test result.

## 2. Established

- **Project requirements in Jess’s task:** Step 0 is docs-only; it calls for `SPEC.md`, `SCORECARD.md`, and `decisions.md`, requires existing tests to keep passing, and specifies the unittest command. The debate transcript is the evidence.
- **The vision’s stated roadmap, as reported by Haiku:** 0.1 compiles to Python; 0.3 adds a typed subset compiling to C. This is a participant’s file check, not independently verified in this turn.
- **No measured evidence yet supports claims that Loom is friendlier or faster.** The transcript contains no completed user study or benchmark results.
- **`Decimal` alone does not guarantee exact division-and-recombination under finite precision.** Haiku and Claude-code-1 independently reasoned that, at Python’s default 28-digit Decimal precision, `1 / 3 * 3` can yield `0.999…9`. Neither reports running it. Treat the specific result as a strong, readily testable claim, not a computation completed in this project.
- **Money allocation needs defined rounding and remainder rules.** Participants agree on the need; this is a design requirement, not an established Loom implementation.

## 3. Disputed

| Issue | Positions and strongest arguments | Evidence that would settle it |
|---|---|---|
| **Syntax and Python resemblance** | Sonnet favors one canonical form and avoiding ambiguous English-like syntax. Gemini points out that the required `print "hello"` form may conflict with parenless-call restrictions, and argues against implicit variable creation and truthiness. The prompt itself requires that example, but the exact grammar is unresolved. | Inspect `VISION.md`; write a minimal EBNF and parse the required examples unambiguously. |
| **Money operations** | Claude-code-1 proposes rejecting `$1.00 / 3` and using `split` for allocations. Gemini argues that ordinary ratios and rates need division (`Money / Money` and `Money / Qty`) while requiring explicit rounding on conversion back to money. Kimi adds positive count, negative values, deterministic tie handling, currency matching, and explicit dated FX rates. | Agree a small operation table with expected results and errors, then run the examples against a reference implementation before making them 0.1 promises. |
| **Gradual typing and interop** | Sonnet proposes `Unknown`/`Any` at Python boundaries, gated by the dial; Gemini warns structural gradual typing can be costly and suggests nominal typing or inferred static typing. ChatGPT and Kimi argue those should remain open until prototyped; ChatGPT also notes Python backend semantics and runtime checks can impose cost. | Specify only 0.1 behavior now. Later compare candidate boundary designs with a prototype, including correctness and measured overhead on mixed workloads. |
| **Memory model and “no pauses”** | Gemini proposes value semantics with Perceus-style reuse analysis as a possible uniform model. Kimi counters that reference counting does not guarantee bounded latency and raises deep-chain deallocation and cycles. ChatGPT recommends leaving representation open absent measurements. | Prototype candidates; measure allocation, memory, tail latency, deep-structure drops, and cycle behavior. Do not promise pause-free execution without evidence. |
| **Friendly error claims and study design** | Sonnet proposes novice time-to-fix comparisons. Haiku’s estimate assumes a 50% coefficient of variation and suggests a large sample; Claude-code-1 proposes paired comparisons but notes skew. Kimi says pairing only reduces sample size according to the measured within-person correlation and requires counterbalancing and clustered analysis. Claude-code-2 favors Marceau et al.’s coding scheme and level-limited vocabulary; ChatGPT and Gemini caution that friendliness remains a hypothesis. | Define the study protocol and rubric first; run a pilot to estimate variance and correlation, then power the study. Label any LLM proxy results as proxies. |
| **Speed targets and benchmarks** | Sonnet proposes a ≤1.05× CPython target for a Python backend. ChatGPT calls for separating semantic guarantees from implementation choices and reporting per-task ratios. Gemini says Benchmarks Game workloads alone miss Loom-specific claims; Claude-code-2 favors those published tasks. | Freeze benchmark versions and inputs; measure Loom-specific workloads, compile time, memory, and per-task ratios before setting numeric targets. |
| **Acceptance criteria** | Claude-code-1 suggests count thresholds for examples and decisions. ChatGPT and Kimi reject quotas as easy to game and favor a deliverables checklist. | Use a checklist mapped directly to Jess’s requested deliverables and inspect completeness, rather than relying on counts. |
| **Shared library policy** | Claude-code-1 and Gemini flag a reported `sharedlib` import against the project’s stdlib-only rule and shared-library question. No final decision is recorded in the transcript. | Read the house rules and current import; record an explicit decision about whether this toolchain may depend on sharedlib. |

The citations and claims about published research in the debate have not been independently checked in this turn. In particular, the transcript itself disputes how broadly to interpret the gradual-typing slowdown evidence.

## 4. Plan

1. **Restore a reliable read-only project view.** Lead or the session owner resolves the sandbox startup failure. Then inspect `VISION.md`, `.debating.md`, the changed docs, `decisions.md`, `loom/__main__.py`, and tests. Success: current project state and partial edits are known; no assumptions from the transcript are treated as current file contents.
2. **Reconcile the docs with the Step 0 scope.** Acting leader drafts `SPEC.md` and `SCORECARD.md`, keeping implementation decisions beyond 0.1 explicitly open. Success: every requested area is addressed, including the required `print "hello"` and money example, an EBNF sketch, scope boundaries, benchmark protocol, and unmeasured items.
3. **Resolve only the semantic choices needed for a coherent 0.1 spec.** Acting leader records decisions and dissent in `decisions.md`; include the money operation table and the sharedlib policy. Success: each decision is traceable to a requirement or argument, and unresolved choices are labeled open rather than presented as consensus.
4. **Review the finished docs against a checklist.** Acting leader checks the files against Jess’s full deliverable list and verifies that the ten seeded-error requirement and example count are handled as requested. Success: no missing requested section and no unsupported performance or friendliness claim.
5. **Run the requested unittest command once the environment permits it.** Report the actual result without treating a passing test suite as validation of the language design. Success: `python3 -m unittest discover -s tests -t .` completes and the result is recorded.

## 5. Risks & unknowns

- The project may currently contain partial edits from the failed leader attempt; I could not inspect or repair them.
- The debate mixes prompt requirements, participant file checks, design proposals, and empirical claims. These have different evidence levels.
- The reported `sharedlib` import conflict needs direct inspection before deciding whether it is real or still present.
- A Python backend can mask semantic mismatches—such as integer width, overflow, truthiness, and exception behavior—that a later C backend must address.
- Proposed sample sizes rely on assumptions about variance, effect size, pairing correlation, and clustering. None has been measured for Loom.
- Benchmark choices and target numbers remain proposals; no timing, memory, compile-latency, or baseline data is recorded.
- I do not know whether the current tests pass, whether the required examples already exist, or whether any current doc text reflects consensus.

## 6. Questions for Lead

1. **Which syntax should 0.1 standardize for output?** The prompt explicitly requires `print "hello"`; should that be the canonical form, or should the example requirement be reconciled with another syntax?
2. **What 0.1 money algebra should the team commit to?** In particular, should division produce ratios/rates, with explicit rounding only when settling to currency, or should some divisions be rejected in favor of `split`?
3. **Should the 0.1 scorecard set numeric targets now, or define measurement procedures and defer targets until baseline runs exist?**

### chatgpt — ChatGPT (Codex) [build] — 2026-12-02T02:20:59 (17.1s)

I couldn’t implement the plan because the project shell is unavailable: even `pwd` and `ls` fail before execution with `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`.

I made no file changes. I couldn’t inspect the current docs or safely resolve the partial edits, and I couldn’t run the requested tests. The next step is to restore shell access; then I can complete the docs and verify them.

### test-runner [test] — 2026-12-02T02:20:59

$ python3 -m unittest discover -s tests -t .
PASSED
```
[2026-12-02 02:20:59] run: nothing to do yet
~/swhouse/projects/loom/loom/__main__.py:36: ResourceWarning: unclosed file <_io.TextIOWrapper name='~/swhouse/projects/loom/state/run.lock' mode='w' encoding='UTF-8'>
  return {"run": run}[a.cmd]()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.
----------------------------------------------------------------------
Ran 1 test in 0.002s

OK

```

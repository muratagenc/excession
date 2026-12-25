# Excession decisions (newest at the bottom)

Format: ## D-NNN YYYY-MM-DD short title / Decision / Why / Dissent / Status
All entries below: Step 0, decided by [opus] after debate round 1; Murat has final say. Decision round decide-1 (2026-12-02) rewrote D-002, D-010, D-015, D-017, D-018 and added D-019..D-022 and D-033; plan-1 (2026-12-02) recorded D-023..D-032 and D-034..D-038, and reconciled D-002/D-019/D-022; step 1a (2026-12-02) added D-039..D-041.

## D-001 2026-12-02 0.1 compiles to Python; no speed claim before 0.3
Decision: Keep the roadmap. 0.1 emits Python. Its speed is reported as a measured ratio vs CPython with all checks on (budget ≤1.5× geomean, no task >3×).
Why: Python output gives the ecosystem on day one. Checked Int overflow, `Any` checks and unit checks all add cost, so a ≤1.05× target would be broken by construction.
Dissent: sonnet proposed ≤1.05×. Rejected (claude-code-1's overhead argument).
Status: decided.

## D-002 2026-12-02 English-like word order through a closed phrase grammar; one canonical form
Decision (supersedes the Step-0 "no English" text; VISION item 2 is delivered, not rejected):
1. **Labels.** A closed reserved set `of to from at by with into over per` may label parameters: `fn buy(qty: Qty[shares], of sym: Symbol)`. A call is then written as a phrase, `buy 3 shares of SPY`. Labels are part of the overload key (D-015). No user-defined labels in 0.x.
2. **Quantities are ordinary values.** `3 shares`, `200 days` are `Qty`/`Duration` literals (SPEC §5), so `let n = 3 shares; buy n of SPY` composes. Unit words come from a closed stdlib table plus declared `unit` types; an unknown or clashing unit is an error at the literal. No count-noun syntax in signatures.
3. **Trailing `if`.** Allowed after one simple statement (not an expression, no `else`): `STMT if COND`. Only one guard per statement. No `unless` (it would be a synonym of `if not`).
4. **`of` after a `%` literal** is the percent operator; everywhere else it is a label (lexical rule).
5. **Names in a guard must be bound** (no implicit subject): `price` must be a parameter, `let`/`var`, or a field (`SPY.price`).
6. **`exc fmt`** emits the trailing form when the statement is a single command call with no `else` and the line fits in 80 columns; otherwise the block form. `fmt(fmt(x)) == fmt(x)` is a 0.2 property test.
Golden examples (SPEC §9): the VISION sentence parses unchanged (0.2); `buy 3 share of SPY` → E043 (unknown unit, did you mean `shares`); `x = a if b if c` → E044 (one trailing `if`, on statements only). (Renumbered from E040/E041 in plan-1 to avoid colliding with SPEC §5's Money±Qty E040 and currency-mismatch E041.)
Why: AppleScript/COBOL fail through open word order; Inform 7 / ACE work with a closed phrase grammar (report, "human language" note). Fixed labels + typed literals give the VISION sentence with one parse. gemini: quantities stay first-class values. deepseek: error codes E043/E044 avoid collision with E040/E041.
Switch rule: if the LLM-proxy fix rate on seeded phrase errors S-14..S-16 is below Python's rate on comparable errors, shrink the label set; if ≥3 real programs need a label outside the set, add it by EEP.
Dissent: sonnet wanted `unless` (rejected: synonym). claude-code-2 wanted count nouns in signatures (rejected: duplicates `Qty`, breaks `let n = 3 shares`). deepseek preferred deferring trailing `if` to 0.2 (kept in 0.1's narrow slice to match step1-brief.md).
Release: 0.1 (narrow slice: `$` USD, `% of`, `shares`/`days` literals, E040 Money±Qty check, single-statement trailing `if` + E044, reserved label words); 0.2 (closed phrase labels `of..per`, full Money/FX/`settle`/`split`, user units, E041–E043, `exc fmt`).
Status: decided.

## D-003 `print "hello"` via a statement-level command call
Decision: `IDENT arg, ...` at the start of a statement is a call only if the next token cannot continue a binary expression. `print -x` gives E013 with the fix `print(-x)`.
Why: Meets VISION's learnability goal while keeping the grammar unambiguous (gemini raised the clash).
Dissent: gemini preferred plain `print("hello")`. Kept the command call because VISION names it explicitly. The rule is narrow and has seeded error S-08.
Status: decided.

## D-004 Names need `let`/`var`; conditions must be Bool; no block colon; tabs are an error
Decision: See SPEC §2.
Why: Each rule removes a silent Python bug class (typo creates a new variable; truthiness). Dropping the colon removes a syntax-error class. That part is a hypothesis, measured with S-01.
Dissent: none recorded.
Status: decided.

## D-005 `%` is only for percent; `mod` and `div` are words
Decision: `5% of x` is percent. Modulo is `mod`, floor division is `div`.
Why: [opus] found that `%` cannot be both the percent suffix and modulo without ambiguity (`5% of $x` vs `a % b`).
Dissent: none yet. Python users will type `%` out of habit, so E-code it with a fix.
Status: decided.

## D-006 No null
Decision: 0.1 has no null value; a failed lookup is a runtime error. `Option` + `match` come in 0.2.
Why: Keeps 0.1 small and meets VISION's safety goal.
Status: decided.

## D-007 The spec owns the semantics: Int64 with checked overflow, Float64, `/` gives a Float
Decision: SPEC §3. Every golden test must pass on both the Python backend and the C backend.
Why: claude-code-2. Python's unbounded ints and banker's `round` would otherwise leak into 0.3 C. Verified: `round(2.5)` → 2 on CPython 3.12.
Dissent: chatgpt. This is a semantic commitment with a run-time cost in Python. Accepted; the cost is reported through the per-check switch.
Status: decided.

## D-008 Money algebra and split
Decision: SPEC §5 table. Exact decimal128 arithmetic, settled only explicitly or for display. `Money / Int` is an error with fixes `split` or `settle`. `Money/Money` gives a Ratio. `Money/Qty` gives a price. FX conversion only with an explicit dated rate. `split`: largest remainder, n>0, sign follows x, remainder goes to the first parts.
Why: sonnet/haiku (no floats; `Decimal(1)/3*3` = 0.999…, verified), gemini (division needs more than split), kimi (edge cases). Split invariants checked: 0 violations in 100 000 random cases.
Dissent: claude-code-1 wanted all money division to be an error. Narrowed per gemini.
Status: decided, implemented in 0.2.

## D-009 Level 0 is inferred static typing; interop values are `Any` with first-order checks
Decision: No dynamic duck-typed level. `Any` exists only at the Python boundary and is checked on first concrete use.
Why: gemini (Takikawa 2016 overheads). Reversible, because no code depends on it yet.
Dissent: kimi/chatgpt: the gradual strategy should stay OPEN. Partly accepted: the cost is measured in L2 before 0.3 commits to it.
Status: decided for 0.1; reviewed at 0.3.

## D-010 2026-12-02 Memory model for the "owned" level: value semantics + RC with reuse
Decision: Value semantics for lists and records everywhere (D-033). C back end (0.3): non-atomic RC with Perceus-style drop/reuse, copy-on-write collections, `inout` parameters, inferred moves, `Arena[T]` for graphs, no user-visible lifetimes. `mode certified` (D-021): no heap after initialisation.
Thread crossing (gemini, chatgpt): a value shared across threads must never be counted non-atomically. Guarantee fixed now: values passed into `par`/`spawn` are either borrowed for the lifetime of the structured scope (no count changes) or marked shared and counted atomically (Lean 4's approach: Ullrich & de Moura, "Counting Immutable Beans", IFL 2019, arXiv:1908.05647). The representation is chosen in 0.3 by measurement.
0.1 (Python back end) guarantees source-level ownership checking only; pause times are CPython's and are not claimed.
Why: Perceus (Reinking, Xie, de Moura, Leijen, PLDI 2021; DOI to be verified by haiku) and Lean 4 show RC + reuse for functional code; Hylo shows value semantics without lifetimes; Rust's lifetimes cost learnability (report D-010 row).
Switch rule: first measurable in 0.3. L4 p99.9 pause > 1 ms on a deep drop → budgeted deferred frees become the default. B3 > 2× idiomatic Rust → arena inference for that allocation pattern. Atomic-count overhead > 10% on the D-022 parallel benchmarks → switch shared values to scope-borrowing only.
Dissent: haiku proposed p99 > 10 ms (rejected: SPEC promises no GC pauses for `owned`).
Release: 0.3 (C back end); ownership checks 0.2.
Status: decided.

## D-011 Effects in 0.2; keywords reserved in 0.1
Decision: Reserve `uses effect owned unsafe ensures requires mode match type` (E001). Interop calls get effect `Unknown`. Effects are a static guarantee only.
Why: claude-code-2 (later releases must not break user code), sonnet (Python cannot enforce effects at run time).
Status: decided.

## D-012 Error style: code, location, fix as code, vocabulary limited by level; AI fixes never applied silently
Decision: SPEC §7.
Why: claude-code-2 (Marceau 2011 language levels), sonnet (AI fixes shown as a diff).
Dissent: claude-code-2's "evidence says friendlier errors don't work" was overstated. gemini cited Becker 2019 (mixed evidence). Recorded as a hypothesis, not a result.
Status: decided.

## D-013 Interop: `use python` in 0.1, C in 0.3; source maps required in 0.1
Decision: `use python` lands in 0.1 with source-mapped `.exc` tracebacks; C interop arrives in 0.3 (expanded in D-034).
Why: sonnet. Tracebacks must show `.exc` lines.
Status: decided.

## D-014 Scorecard method
Decision: CLBG tasks plus idiomatic baselines plus Excession tasks L1–L4. Kalibera & Jones protocol. Per-task ratios first; one task >2× worse blocks a release. Human study marked not measurable; LLM proxy labelled. Power uses n≈63(1−ρ) for paired designs, with counterbalancing.
Why: claude-code-2, gemini, chatgpt, haiku, kimi (kimi corrected the paired-n claim; [opus] re-derived it: σ_d² = 2σ²(1−ρ)).
Status: decided.

## D-015 2026-12-02 Multiple dispatch, queries and rules enter in restricted forms
Decision (VISION goals kept; free forms are what is restricted):
- **Multiple dispatch (Julia)** = static overloading on all argument types (labels included, D-002) plus traits, resolved at compile time. Coherence rule, checkable locally: (a) overloads generic in any position may only be written in the function's own module; (b) another module may add an overload only if every position is a concrete type and at least one type is its own; (c) overloads travel with the function or the type, and module import cycles are an error. Then two colliding overloads `f(Foo, Bar)` can only be written by a module that sees both, so ambiguity is an error at definition, never at the call. Closes gemini's `f(Foo, T: Tr)` vs `f(U: Tr, Bar)` hole by forbidding both outside `f`'s module. No open runtime multimethods. Release 0.4.
- **SQL** → query comprehensions over `series`/tables (`from x in t where … select …`), typed, compiled to loops. Release 0.5 (Track A).
- **Prolog** → stratified Datalog as a library (`rules`), no cut, no unification on arbitrary terms, termination guaranteed. Release 1.x.
- Kept bans (they remove no VISION goal): truthiness; implicit numeric/currency conversion; free word order (D-002 delivers English-like code instead); user macros and operator overloading in 0.x (restricted hygienic macros 1.x).
Why: Julia correctness debt, Fortress dispatch cost, Prolog cut, Scala implicits (report D-015 row); coherence after Rust's orphan rule.
Switch rule: if 3 real programs need open extension, add dynamic dispatch on the first argument only through trait objects. If compile time for overload resolution exceeds 10% of L3 cold compile, cap overload sets per name.
Dissent: chatgpt asked for a cross-module collision example in SPEC (accepted; added at 0.4 with the feature).
Status: decided.

## D-016 Executable docs and a Step-0 acceptance checklist (not quotas)
Decision: Use `excession`/`expect` pairs and `seeded` records (claude-code-1). `tests/test_docs.py` checks the shape: every excession block is paired, ≥10 examples for 0.1, 10 seeded errors with all fields, and every D-entry has Decision/Why/Status.
Why: kimi: a `grep -c` quota can be gamed. The test checks completeness of structure instead.
Status: decided.

## D-017 2026-12-02 Dependencies: standard library only (Murat's order)
Decision: Excession is a public product. The toolchain (`excession/`) and its tests use only the Python 3.10+ standard library: no sharedlib, claude_cli or pip packages. The scaffold's sharedlib imports are removed from `excession/__main__.py`. House rule 2 runs one way: generic code written here is COPIED into ~/swhouse/libs/sharedlib for other projects; Excession never imports it. Measurement tools call a local model over HTTP with `urllib`, not `sharedlib.ollama`.
Why: anyone who clones the repo must run it with plain Python. Verified 2026-12-02: `python3 -I -m unittest discover -s tests -t .` failed with `ModuleNotFoundError: No module named 'sharedlib'` before the fix.
Switch rule: none (owner decision). Gate: `tests/test_stdlib_only.py` (AST scan against `sys.stdlib_module_names` minus modules added after 3.10). When CI exists, run it on 3.10 and on the newest Python.
Dissent: gemini preferred a pinned 3.10 module allowlist (rejected for now: the 3.10 CI run is the real check; the deny-list covers the known gap, `tomllib`).
Status: decided.

## D-018 2026-12-02 Rule 2 (shared library): copy, never import
Decision: `money` (decimal Money, settle, split by largest remainder) and `benchstats` (bootstrap CI, geomean, Kalibera–Jones run plan) are generic. When Excession writes them (0.2 and 0.3), the builder copies each into ~/swhouse/libs/sharedlib with its tests in the same session. The compiler (parser, checker, back ends) stays here.
Why: house rule 2 plus D-017.
Switch rule: if the two copies drift (a bug fixed in one only), add a diff check to `proj test all`.
Status: decided.

## D-019 2026-12-02 Hardware: detect everything, use what is safe, claim only what is measured
Decision:
- **Profile.** `exc hw` and the installer write `~/.config/excession/hw.json`: CPU arch, cores/threads, SIMD (SSE4.2/AVX2/AVX-512/NEON/SVE), RAM, GPUs (NVIDIA CUDA, AMD ROCm, Apple Metal, Intel), NPUs/TPUs (Google TPU, Apple Neural Engine, Intel/Qualcomm NPU), driver versions, and a fingerprint. Detection reads OS files (`/proc/cpuinfo`, `/sys`, `sysctl`), may run vendor tools by absolute path with a 2 s timeout, never fails (unknown = "not detected"), and re-runs when the fingerprint changes. `exc hw --explain` shows the device each construct would use.
- **No device code.** Pure `par for`/`map`/`reduce` (D-022) runs on all CPU cores; pure array/tensor functions go to GPU/TPU through a cost model; CPU fallback is automatic and logged, never silent.
- **Results.** Exact types (Int, Money, Bool) bit-identical on every device; floats within a per-dtype tolerance declared in the golden test (D-026); `strict` mode fixes the reduction order.
- **Releases.** 0.1: detect and report (`exc hw`). 0.1.1: pure `par` over processes above a calibrated size (D-022, D-038). 0.3: C thread pool + SIMD multiversioning from the profile. 0.5 (Track A): pure `Array[T]` IR lowered to `jax.lax`/`jax.numpy` via user-installed `jax.jit`/`jax.export` (6-month compatibility guarantee; CUDA, ROCm, TPU; compiler stays stdlib-only). 1.x: versioned portable StableHLO bytecode / IREE for standalone C (Metal/Vulkan) and vendor NPUs.
- **Claims gate.** "Uses your GPU/TPU" is published only after SCORECARD has a device row (device, driver, speed-up vs CPU with 95% CI) on ≥2 vendors and the golden tests pass on that device.
Why: report D-019 row (PJRT, launch overhead, jax-metal skew); `heterogeneous_hardware.md:59-64` (pretty-printed/raw StableHLO text has no compatibility guarantee, whereas `jax.export` guarantees 6-month forward compatibility); sonnet (float non-associativity; no silent fallback).
Switch rule: placement picks the slower device in >10% of the size sweep → recalibrate the cost model; the `jax.export`/PJRT path fails on a vendor → that vendor moves to IREE; a device exceeds tolerance → disabled for that dtype.
Status: decided.

## D-020 2026-12-02 Quantum: linear qubits, measurement as an effect, OpenQASM 3 first
Decision: `Qubit` is a **linear** resource: it cannot be copied (no-cloning) and must be consumed by `measure` (returns Bool, effect `Measure`) or by an explicit `discard q` (traces the qubit out; no hidden measurement). `quantum fn` is a kernel subset; automatic uncomputation and `adjoint` only for `qfree` code (Silq). Output: OpenQASM 3 first, then QIR Base. Built-in statevector simulator with seeded replay (golden test: Bell pair, 10 000 shots, |P(00)−0.5| < 0.02 at a fixed seed). Cloud QPUs through optional Python packages; a billable QPU is never chosen automatically.
Why: report D-020 row (Guppy, Silq, Braket/QDK formats). chatgpt: dropping a qubit is a partial trace, not a measurement, so the language makes discard explicit rather than calling affine types unsound.
Switch rule: a provider rejects valid QASM3 features → emit that provider's profile subset; QIR Adaptive is added when a target used by users needs loops.
Dissent: sonnet proposed affine qubits (rejected: silent drop hides entanglement loss).
Release: 0.6; QIR Adaptive 1.x. Reserved word `quantum` from 0.1.
Status: decided.

## D-021 2026-12-02 Human interface and the certified (implant-class) profile
Decision:
- **Syntax and errors (now).** Locality rules: max-nesting lint, full-word names in the stdlib, no garden-path grammar (D-002 phrase grammar is closed). Errors follow D-012 and D-025; measured by the LLM-proxy fix rate (SCORECARD §3), a soft-preview Pyodide playground + H1 Round 1 think-aloud pulled forward to 0.2 (before freezing 0.2 phrase syntax / 0.3 IR; public announcement stays at 0.4), and the H3 human study (0.8).
- **Languages.** English canonical keywords. Translatable error catalog from 0.2. Reversible skins (localized keywords, explicit-end, spoken names) in 0.8; a skin that does not round-trip through `exc fmt` does not ship. Unicode identifiers with bidi/confusable lint from 0.2.
- **`mode certified`** (implant-class): the subset with no heap after initialisation, no recursion without a proven bound, no `unsafe`, no `Unknown` effect, bounded loops, `requires`/`ensures` contracts checked statically where possible, an `Egress` effect gated by a `Consent` capability for every path where data leaves the device, MISRA-oriented C emission targeting CompCert, and a static WCET/stack bounds report. Guarantees are claimed only for the C back end. Track C (`0.7`); never claimed for the Python back end.
Why: report D-021 row (Ivanova, Cowan, Hedy, Guo, CodeTalk, Ferrocene, IEC 62304).
Switch rule: "friendlier" claims only after the H3 RCT row; if a certified-profile program exceeds its reported stack/WCET bound in testing, the profile's analysis is fixed before the next release.
Status: decided.

## D-022 2026-12-02 Concurrency and parallelism: layered model
Decision: (1) `par for`/`map`/`reduce` over pure code, work-stealing; (2) structured tasks `scope` + `spawn` (tasks cannot outlive their scope); (3) suspension driven by effects, no async/await colouring; (4) channels; (5) supervised processes exchanging values (Erlang style); (6) distributed processes with the same API; SIMD from the hardware profile (D-019); GPU/TPU offload only for pure array functions.
Race guarantee (kimi): data-race freedom holds for Excession values without `Unknown` or `unsafe` effects; shared mutation only through `Shared[T]` (mutex/atomic). Python interop values carry `Unknown` and are excluded from the proof.
0.1.1 honestly offers: threads for I/O, and `multiprocessing` for pure CPU work above a calibrated size using a module-level worker in `excession/par_runtime.py` plus `Pool(initializer=...)` compiling a **definitions-only** payload (records and functions only, never top-level statements). Verified 2026-12-02: `exec()`-compiled functions have `__module__ = None` and raise `PicklingError` in `Pool.map` on **every** start method (both `fork` and `spawn`); definitions-only worker init also prevents duplicating top-level `print`s/side effects. Gated on both `fork` and `spawn` proving top-level `print` runs once. C back end: fibers plus work-stealing.
Why: Cilk/Rayon, Erlang, Pony, OCaml 5 effects (report D-022 row). kimi: moving `par` to 0.1.1 keeps 0.1 single-session buildable and faithful to step1-brief.md.
Switch rule: measured speed-up on pure workloads < 0.5 × cores at the calibrated size → raise the threshold; CPython free-threading is the default at 0.3 time → the Python back end switches from processes to threads.
Release: 0.1.1 (`par` over processes), 0.2 (scope/spawn, channels), 0.3 (C runtime + SIMD), 0.5 (supervision, Track A), 1.x (distributed).
Status: decided.

## D-023 2026-12-02 Python stdlib host; single mid-level IR feeding text-emitter back ends
Decision: The compiler host stays Python 3.10+ (standard library only, D-017). The front end lowers to one mid-level Excession IR (0.3), which prints text for four consumers: Python (0.1 dev tier, oracle, Pyodide playground), C (0.3 native speed, Wasm, CompCert), `jax.lax`/`jax.numpy` via `jax.jit`/`jax.export` (0.5 Track A accelerators, avoiding unguaranteed raw StableHLO text; portable versioned StableHLO bytecode / IREE moves to standalone C in 1.x), and OpenQASM 3 / QIR (0.6 Track Q quantum). No linking of LLVM or MLIR C++ APIs in 0.x.
Why: Zig/Lean/Koka show C emission delivers near-C speed cheaply; lowering pure array IR through `jax.export` (and QASM3 text for quantum) avoids tracking LLVM HEAD or unguaranteed raw StableHLO text (`heterogeneous_hardware.md:59-64`); Go 1.5 and Roc rewrites prove premature host rewrites stall progress by >1 year (report, compiler_architecture.md).
Switch rule: If L3 cold compile > 200 ms/1k lines or L3 incremental > 100 ms at Core 1.0, self-host the front end via the C back end. If C back end exceeds 2× idiomatic C for C-level reasons on B1–B4, add LLVM IR text emission.
Dissent: The compiler_architecture research note favored Rust as host (rejected: conflicts with D-017 stdlib-only portability and browser Pyodide execution).
Release: 0.1 (Python emitter), 0.3 (IR + C emitter), 0.5 (`jax.lax`/`jax.export`), 0.6 (OpenQASM 3 / QIR), 1.x (portable StableHLO bytecode / IREE).
Status: decided.

## D-024 2026-12-02 Single lossless front end from 0.1 (flat token stream + token-span AST)
Decision: Build ONE hand-written lossless front end in 0.1 using a flat lossless token stream (preserving whitespace, indentation, newlines, and comments as trivia tokens) paired with an AST whose nodes store token-index spans. Concatenating the token stream reproduces the input byte-for-byte for `exc fmt`, `exc fix`, and skins without rewriting the parser in 0.2 or implementing Roslyn-style red–green object facades in pure Python. Defer an incremental query engine until L3 incremental exceeds 100 ms.
Why: The report's plan (`P2-1`) scheduled a throwaway 0.1 parser immediately replaced by a red–green tree + salsa query engine in 0.2, repeating Roc's rewrite tax while bloating Python object allocation against the 200 ms cold-compile budget (gemini, kimi).
Switch rule: If a 1-line edit in a 5,000-line program (L3 incremental) exceeds 100 ms in 0.2/0.3, add per-item memoized semantic queries keyed by item path (keeping positions out of query results).
Dissent: Report `P2-1` preferred a Roslyn red–green tree + salsa query engine in 0.2 (rejected: premature complexity and Python allocation overhead).
Release: 0.1 (lossless token stream + AST), 0.2 (`exc fmt`), 0.3+ (incremental queries if L3 triggers).
Status: decided.

## D-025 2026-12-02 Structured diagnostic model, applicability levels, and JSON error catalog
Decision: One diagnostic data model (code, spans, message id, level-checked text, fixes with rustc-style applicability `MachineApplicable` / `HasPlaceholders` / `MaybeIncorrect`) rendered as human text, `exc check --format=json` (JSONL), and LSP diagnostics. Error templates live in `messages/en.json` (JSON, not TOML, for zero-dependency Python 3.10 compatibility under D-017) shared by `exc check`, `exc explain`, and translations. Opt-in local error-frequency log guides which messages get rewritten next.
Why: rustc JSON + applicability makes `exc fix` and AI agents safe; Decaf (Becker 2016) and Santos & Becker (2024) show hand-written frequency-ranked messages beat stock and raw LLM explanations; JSON avoids Python 3.11+ `tomllib` (gemini).
Switch rule: Any error code covering > 2% of logged errors whose A1 fix rate trails peer codes is rewritten before the next minor release.
Dissent: Report `P2-11` specified `messages/en.toml` (changed to `.json` to satisfy Python 3.10 stdlib-only D-017 without a TOML parser in 0.1–0.2).
Release: 0.1 (diagnostic model + JSONL + `explain`), 0.2 (`messages/en.json` catalog + opt-in log).
Status: decided.

## D-026 2026-12-02 Cross-device numerics contract
Decision: Exact types (`Int`, `Money`, `Bool`, `Fixed`) are bit-identical across CPU, GPU, and TPU. Floating-point types follow IEEE-754 per operation with a documented per-dtype tolerance table across devices. `strict` mode enforces fixed reduction order, disables FMA contraction, requires explicit matmul precision, and forbids silent bf16 downcast.
Why: ORNL (arXiv:2408.05148) shows cross-device FP non-associativity is physical reality (reordered FP64 sums drift ~3e-14; deterministic scatter costs up to 12.6× on H100, while deterministic reductions cost 0.2–7.8%). Honest tolerances deliver VISION 11 without false claims.
Switch rule: Any device exceeding the declared golden tolerance for a dtype is automatically disabled for that dtype until fixed.
Dissent: None recorded.
Release: 0.3 (`strict` CPU/SIMD), 0.5 (Track A GPU/TPU tolerance table).
Status: decided.

## D-027 2026-12-02 First killer domain (beachhead): local, deterministic money and CSV ledger automation
Decision: Excession's launch beachhead is local, deterministic money- and unit-safe ledger/CSV automation (reconciliation, splitting, personal finance, billing rules, backtest tables) backed by flagship stdlib modules `money`, `ledger`, and `series` plus seamless Python interop. The 0.4 browser tour leads with exact decimal splitting, compile-time rejection of dollars-plus-shares, and Python interop — requiring zero API keys or brokerage accounts. Live trading rules and audited `AI` effects remain 0.2+ features, not launch prerequisites.
Why: TypeScript succeeded by solving a bug class the host ecosystem cannot absorb at near-zero migration cost. Generic "data scripts" collide with pandas/polars; live broker trading requires credentials and risk; local money/CSV automation showcases exact decimals, unit safety, and value semantics in 60 seconds (kimi, gemini).
Switch rule: If the 0.4 announcement draws < 100 opt-in tour completions on the money/ledger tour within 60 days, re-run the beachhead debate with playground telemetry.
Dissent: Report proposed broader "trading rules and data scripts" (narrowed per kimi to remove external-account friction at launch).
Release: 0.1 (vertical slice), 0.2 (`money`/`ledger`), 0.4 (`series` + playground tour).
Status: decided.

## D-028 2026-12-02 Packages, editions, and 3.10-compatible config formats
Decision: Projects use `exc.toml` (with `edition = "2027"`) parsed by a strict <=150-LOC stdlib TOML-subset parser (tables, strings, numbers, bools, arrays, comments) tested differentially against Python 3.11+ `tomllib` in CI to preserve Python 3.10 compatibility (D-017). Lockfiles use `exc.lock.json` (stdlib `json`, SHA-256 hashes). Git dependencies and Excession-to-Python wheels published to PyPI via trusted publishing (OIDC); no custom package registry in 0.x.
Why: Gleam reusing Hex and `uv`/PyPI trusted publishing show reusing an existing registry saves years of infrastructure work; a small subset parser gives humans readable `exc.toml` while staying Python 3.10 stdlib-only.
Switch rule: Start an Excession registry only when > 200 public Excession packages exist. If the subset TOML parser accumulates > 2 spec-mismatch bugs in 0.4, switch project manifests to `exc.json`.
Dissent: gemini noted `exc.json` avoids writing even a 150-LOC parser (kept `exc.toml` for human ergonomics, gated by differential `tomllib` tests).
Release: 0.4.
Status: decided.

## D-029 2026-12-02 Governance, authorship, and community openness
Decision: Murat A. Genc is BDFL and sole owner; the AI debate team is an advisory/engineering tool whose debates and decisions are published transparently in `debates/` and `decisions.md`. Publish `GOVERNANCE.md` (with succession note), `CONTRIBUTING.md` (0.x: issues and EEPs welcome; external code PRs open at 0.4 once CI and differential tests make review cheap), `TRADEMARKS.md` (draft for comment modeled on Rust's final permissive policy), and `eep/0000-template.md`. No foundation until sponsorship exceeds one full-time salary or >= 3 organizations use Excession in production.
Why: Elm suffered backlash from invisible decisions; Rust 2023 showed trademark drafts must seek comment early; Zig/Anthropic 2026 debates show AI-built projects need explicit human ownership and contribution rules (governance_and_launch.md).
Switch rule: Open external code PRs at 0.4 once differential fuzzing + CI verify every PR automatically; evaluate a foundation when funding or 3 production users trigger it.
Dissent: None recorded.
Release: Phase 0 (docs), 0.4 (external PRs).
Status: decided.

## D-030 2026-12-02 Credibility gates, honest status labels, and launch discipline
Decision: Every feature in public docs carries one of three labels: `shipped`, `in progress`, or `planned`. Automated `tests/test_claims.py` rejects unqualified superlatives (`fastest`, `friendliest`, `as fast as C`, etc.) unless backed by a dated `SCORECARD.md` §6 row. External oracles (CPython, gcc/clang, external OpenQASM 3 parser, NumPy) verify correctness. The README quick start runs verbatim on clean machines in CI. No public announcement before 0.4 (playground, LSP, tour, signed or transparently documented binaries); the launch post includes known limitations and a transparency log (debates, models, costs).
Why: V, early Mojo, and Anthropic's C-compiler hello-world issue #1 show overclaiming destroys trust instantly; external verifiers and runnable tests are how AI-built work earns credibility.
Switch rule: Any broken quick-start CI run or uncited superlative blocks merge immediately (policy; no relaxation).
Dissent: None recorded.
Release: Phase 0 (`tests/test_claims.py` + labels), 0.1 (clean-machine CI), 0.4 (public launch).
Status: decided.

## D-031 2026-12-02 AI-native syntax policy: tolerant input, canonical output
Decision: Common Python habits (`:` after block headers, `%` as modulo, truthiness, `None`, bare assignment) remain compile errors (preserving bug-class elimination) but emit `MachineApplicable` fixes; `exc fix --python-habits` rewrites them to canonical Excession. Pair with `exc mcp` (0.4), `llms.txt`, per-error `.md` pages, and an Apache-2.0 compiler-validated HumanEval corpus (MultiPL-E style) to escape the no-resource LLM trap.
Why: 2026 studies show 0–1% pass rates on no-resource languages, while MultiPL-T test-validated data doubled Racket/OCaml scores and transferred best from Python-close syntax (developer_experience.md).
Switch rule: If A2 shows > 25% of LLM failures on Excession are Python-habit syntax even after `exc fix` is available, promote those habits to parser-level fix-and-warn diagnostics.
Dissent: None recorded.
Release: 0.2 (habit fix table), 0.4 (`exc fix --python-habits`, `exc mcp`, corpus, A2 row).
Status: decided.

## D-032 2026-12-02 AI calls as a typed, logged, failure-aware `AI` effect
Decision: `ask` carries effect `AI`, returns `Result[T, AiError]`, requires a timeout, logs model/prompt-hash/latency/cost (when reported), and calls any user-configured HTTP endpoint via stdlib `urllib` (D-017). The compiler/toolchain itself never calls an AI. Tests use a deterministic fake HTTP provider.
Why: Delivers VISION's AI-native effect safely without vendor lock-in or pip dependencies.
Switch rule: If > 3 real programs require streaming token callbacks, add `ask_stream` returning a fallible iterator in 0.4+.
Dissent: None recorded.
Release: 0.2.
Status: decided.

## D-033 2026-12-02 Value semantics for lists and records, correctness first in Python output
Decision: assignment, argument passing and return behave as copies for lists and records. 0.1's Python output copies mutable aggregates (deep) on every binding, argument pass and return; immutable scalars and strings are shared. Copy elision / copy-on-write come later, only where alias analysis proves the same output.
Why: kimi showed that copying only into `var` lets `var a = [1]; let b = a; a.append(2)` print `2` for `b.length()`; D-007 parity requires `1`. 0.1 makes no speed claim (D-001), so correctness wins.
Switch rule: when the B-tasks show copying costs > 1.5× geomean (D-001 budget), add elision for the hot pattern, gated by the SPEC §9 D-033 golden tests on both back ends.
Status: decided.

## D-034 2026-12-02 Staged interop path (Python, C, wheels, C++)
Decision: Python→Excession (`use python`) in 0.1; C FFI (`extern fn` inside `unsafe`) in 0.3; Excession→Python wheels (`exc build --wheel`) in 0.4; C header import (`use c "m.h"`) in 0.5; C++ interop in 1.x.
Why: Day-one Python ecosystem access prevents the Swift-for-TensorFlow/Dart-1 isolation trap; staged C/wheel/header interop matches backend maturity without blocking early releases.
Switch rule: If >= 3 beachhead users need C header import before 0.5, pull `use c` forward into 0.4.1 via libclang-free header subset parsing.
Dissent: None recorded.
Release: 0.1 / 0.3 / 0.4 / 0.5 / 1.x.
Status: decided.

## D-035 2026-12-02 Feature-admission gate (Hoare rule)
Decision: No language feature enters SPEC without: (1) a VISION item it serves, (2) cited evidence or measured need, (3) `excession`/`expect` golden tests, (4) error code(s) for misuse with fixes, (5) a Cognitive Dimensions note, and (6) an update to the "not in this release" list. Every debate brief also answers "should this be in sharedlib?" (D-018).
Why: Hoare (1980/81): "a feature which is included before it is fully understood can never be removed later." Guards against PL/I and ALGOL 68 bloat.
Switch rule: None (permanent engineering gate; audited in `tests/test_docs.py` and PR/session review).
Dissent: None recorded.
Release: Phase 0 (active immediately).
Status: decided.

## D-036 2026-12-02 Bidirectional local type inference per function
Decision: Type inference is bidirectional and local per function (refining SPEC §3's "Hindley–Milner style"); no whole-program cross-module inference. Level 0 infers local and function types within a module and surfaces signatures on hover/check; Level 1 requires annotations on public functions.
Why: Whole-program inference (Crystal) kills incremental compilation and produces nonlocal error messages; bidirectional local inference keeps separate compilation fast and error locations exact.
Switch rule: If novice testing (H2/H3) shows inferred Level-0 function boundaries cause > 20% nonlocal error confusion, add an opt-in quick-fix to insert inferred signatures.
Dissent: None recorded.
Release: 0.1.
Status: decided.

## D-037 2026-12-02 Release train and compatibility editions
Decision: Starting at 0.1, ship a patch release every 4 weeks containing whatever passed its tests; ship minor versions when their phase gate passes. After Core 1.0, ship language editions every 3 years with automated `exc fix --edition` migration and keep named compatibility switches for >= 2 years.
Why: C++ (3-year train), Java (6-month cadence), Rust editions, and Go GODEBUG prevent the Python 2→3 / Scala 2→3 / Perl 6 decade-long ecosystem splits.
Switch rule: If a 4-week patch window has zero user-visible fixes, skip that patch rather than shipping an empty tag.
Dissent: None recorded.
Release: 0.1 (patch train), 0.4 (edition field), 1.0 (compatibility promise).
Status: decided.

## D-038 2026-12-02 Decoupled Core 1.0 plus independent Profile tracks; `0.1.1` boundary
Decision: Keep all 14 VISION goals (none dropped), but decouple **Core 1.0** (`0.1` → `0.1.1` → `0.2` → `0.3` → `0.4` launch → `1.0` core stability, ~267 pts) from four independent **Profile tracks** that branch off 0.3's IR/C runtime and ship on their own acceptance gates without delaying Core 1.0: Track A (`0.5` Arrays/Accelerators/Supervision/Wasm), Track Q (`0.6` Quantum), Track C (`0.7` Certified Implant-Class), and Track H (`0.8` Human Interface & RCT, starting H1 evidence collection in 0.2's soft-preview playground). Move first benchmarks (`P1-5`) and process-based `par` (`P1-6`) to **`0.1.1`** so `0.1` (step 1a + 1b) stays buildable in single sessions.
Why: The report's 515-point pre-1.0 waterfall coupled core language stability to external GPU/TPU/QPU hardware and human RCT timelines, risking the Red/Perl 6 stall (gemini, kimi). Gleam won 70% admiration by stabilizing a small core + tooling first.
Switch rule: If Core 0.3→0.4 takes > 6 months, split `0.4` into `0.4` (LSP + packages + playground) and `0.4.1` (traits/overloading/corpus) rather than delaying the first public launch.
Dissent: Report coupled 0.5–0.8 as prerequisites to 1.0 (rejected: hardware/RCT calendars must not block core stability).
Release: Active immediately in ROADMAP.md.
Status: decided.

## D-039 2026-12-02 Range semantics: inclusive `..` and exclusive `..<`
Decision: `a..b` is inclusive `[a, b]` and `a..<b` is exclusive `[a, b)`, `Int` endpoints only, ascending step `+1`. Reversed ranges (`3..1`, `1..<1`) are empty (zero iterations).
Why: kimi noted SPEC §9 used `1..10` without fixing endpoint inclusivity, endpoint types, or reversed behavior, risking Python/C backend divergence under D-007.
Switch rule: if real programs frequently need descending ranges, add an explicit step helper rather than making `..` implicitly reverse.
Dissent: none.
Release: 0.1.
Status: decided.

## D-040 2026-12-02 0.1 function inference: intra-file monomorphic inference for unannotated `fn`
Decision: Refining D-036 for Level-0 unannotated functions in 0.1 (e.g. `fn area(w, h) return w * h`): parameter and return types are inferred across the current file from function bodies and call sites, monomorphically (one concrete type per parameter; forward calls supported; no implicit numeric default and no polymorphism in 0.1). Unconstrained parameters emit `E022` (with an annotation fix); incompatible call sites emit `E023`.
Why: kimi showed `fn area(w, h) return w * h` cannot be typed purely locally without call-site constraints because `*` supports multiple numeric/money types. Single-file monomorphic inference keeps 0.1 deterministic and sound without adding generics prematurely.
Switch rule: if real 0.1/0.2 programs routinely call one helper at multiple concrete numeric types, add explicit Level-1 generics in 0.2 (already planned in SPEC §3).
Dissent: none.
Release: 0.1.
Status: decided.

## D-041 2026-12-02 0.1 Python AST backend and tolerant-input habit fixes (`E004`, `E005`)
Decision: (1) The 0.1 Python backend emits a Python `ast.Module` directly (with original `.exc` line/column offsets attached to every AST node and compiled with the `.exc` filename) rather than string-templated Python source, catching all runtime exceptions at the runner boundary so zero `.py` tracebacks leak. (2) Canonical Python interop syntax stays `use python "math"` (SPEC §6/§8); unquoted `use python math` emits `E004` with a `MachineApplicable` fix to add quotes (D-002 no synonyms, D-031 tolerant input). Binary `%` emits `E005` with a `MachineApplicable` fix to use `mod` (D-005). (3) D-033 deep-copy runtime helper copies Excession lists and records only and leaves opaque Python `Any` objects untouched.
Why: kimi showed AST emission eliminates string-escaping bugs and gives exact bytecode source locations; gemini caught that `copy.deepcopy` on Python `Any` modules/handles breaks interop.
Switch rule: if Python AST emission exceeds L3 cold compile budget (>200 ms / 1k lines in 0.1.1), profile AST construction vs text emission before changing backends.
Dissent: none.
Release: 0.1.
Status: decided.

## D-042 2026-12-02 0.1 soundness hardening: no nested shadowing, action-only trailing `if`, fail-closed `Any`, definite returns, and lvalue mutation receivers
Decision: (1) Nested blocks (`if`/`while`/`for`) may not shadow an already visible binding in the same function or top-level scope (`E016`), and non-parameter locals inside a function may not shadow a top-level global inside a nested block or after reading it; function parameters may reuse top-level names (e.g. `examples/trading_rule.exc`) and sequential sibling `for` loops may reuse loop names. (2) Trailing `if` applies only to action statements (`assign`, `return`, `cmdcall`, `expr`), rejecting `let`/`var`/`use` with `E044`. (3) Reserved 0.2 phrase labels (`of to from at by with into over per`) emit `E001` everywhere in 0.1 except `% of`. (4) D-009 transient `Any` checks fail closed and run on all `Any`→concrete boundaries (`let`, assignment, `return`, typed `fn` args, record fields, `List.append`). (5) Value-returning functions require definite `return` on every control-flow path (`E023`, upholding D-006 "No null"). (6) Indexed mutation receivers (`xs[0].append(...)`, `xs[0][0] = ...`, `boxes[0].v = ...`) resolve live bounds-checked references (`_exc_index_ref`) while value reads keep D-033 copying (`_exc_index_get`). (7) Mixed `Int / Float` is rejected (`E023`, SPEC §3) and record fields are mangled safely in Python AST while preserving display names.
Why: Code audit by gemini and kimi caught six soundness/spec bugs plus nested-collection mutation failure on the initial 0.1 build; forbidding nested shadowing keeps Python and future C scoping identical without an alpha-renaming pass.
Switch rule: If real 0.2+ programs require intentional block shadowing, add scope-id alpha-renaming in the 0.3 IR/C lowering rather than silently overwriting outer Python locals.
Dissent: gemini initially preferred codegen alpha-renaming for block shadowing; accepted kimi's simpler `E016` restriction for 0.1 while keeping parameter shadowing of globals so `examples/trading_rule.exc` works cleanly.
Release: 0.1.
Status: decided.

## D-043 2026-12-02 0.1 semantics & codegen refinements: `% of` promotion, `Any`-to-`Bool` condition guard, and in-range literal folding
Decision: (1) `p% of x`: `Money[CUR]` and `Qty[u]` retain their outer type (`Money` stays exact decimal128), while `Int` and `Float` promote to `Float` (`5% of 200` → `10.0`, `5% of 3` → `0.15`), matching SPEC §5's amended table and `Int / Int → Float`. (2) Extending D-009/D-042, Python `Any` values entering `if`, `while`, trailing `if`, `not`, `and`, or `or` conditions are checked via `_exc_check_any(..., "Bool")` (`E052`), preventing Python truthiness from leaking through interop. (3) In `excession/codegen.py`, elide `_exc_check_i64` for compile-time in-range `IntLit`, negated `IntLit` (including `-9223372036854775808`), and integer `UnitLit` while retaining runtime `E030` timing for out-of-range literals so earlier side effects (e.g. `print "before"`) are not suppressed.
Why: deepseek caught the SPEC §5 vs runtime divergence on `% of Int` and the per-literal `_exc_check_i64` overhead; kimi proved moving out-of-range literals to check time is not output-identical and breaks `-9223372036854775808` if done naively; gemini found `if math.sqrt(4.0)` still leaked Python truthiness after D-042.
Switch rule: If B1–B4 benchmarks (0.1.1) show remaining runtime checks exceed the ≤1.5× geomean budget (D-001), profile and fold statically-bounded loop counters next; if real users expect `5% of 200` to be `Int` when exact, revisit only before Core 1.0 with a cross-backend conformance test.
Dissent: deepseek preferred check-time `E030` on out-of-range literals (rejected per kimi's output-equivalence proof on earlier side effects).
Release: 0.1.
Status: decided.

## D-044 2026-12-02 0.1 installers, pure-Python wheel, CI release matrix, and `hw.json` v1
Decision: (1) Ship a zero-dependency pure-Python wheel (`py3-none-any`, `pyproject.toml` using PEP 639 `setuptools>=77.0.0`, `license = "Apache-2.0"`, explicit `license-files = ["LICENSE", "NOTICE", "AUTHORS.md"]`, console script `exc = excession.__main__:main`, author Murat A. Genc, `requires-python >=3.10`) alongside user-space installers (`install.sh`/`uninstall.sh` for Linux/macOS into `~/.local/share/excession` + `~/.local/bin`; `install.ps1` + `exc.cmd` only — no `exc.ps1` shim — for Windows x64/ARM64 into `%LOCALAPPDATA%\excession` without admin rights, UTF-8 without BOM, missing-Python error guards, and local uninstaller copy) and `.gitattributes` enforcing LF for POSIX scripts and CRLF for Windows `.ps1`/`.cmd`. (2) Build standalone `--onefile` binaries in CI only (`.github/workflows/release.yml` on `v*` tags via PyInstaller; never a runtime dependency) with five required targets (`ubuntu-latest`/`linux-x86_64`, `ubuntu-24.04-arm`/`linux-arm64`, `macos-15`/`macos-arm64`, `macos-15-intel`/`macos-x86_64`, `windows-latest`/`windows-x64`) plus a separate optional `build-windows-arm64` job (`windows-11-arm`, `continue-on-error: true`, `timeout-minutes: 30`) so an unavailable Windows ARM64 runner never skips the `release` job; smoke-test `run`, `explain`, `check --format=json`, and `hw --no-save --json` arch before upload, validate required assets, and publish `SHA256SUMS.txt` plus wheel/sdist (`workflow_dispatch` runs build + verification only). Document unsigned SmartScreen/Gatekeeper prompts honestly in `INSTALL.md`. (3) Implement stdlib-only `excession/hwprofile.py` + `exc hw` (`--json`, `--explain`, `--no-save`) writing `hw.json` v1 (`schema_version: 1`, `os`, `cpu` with `simd`, `ram`, `unified_memory`, `gpus`, `npus`, `fingerprint`) with a 2 s tool timeout, batched single-PowerShell WQL/registry probe on Windows (64-bit `qwMemorySize` with honest `None` fallback when 32-bit `AdapterRAM` saturates), and zero-crash missing-tool fallback. (4) Defer the physical copy of the generic `hwprofile` core + tests into `~/swhouse/libs/sharedlib` (D-018) to a separate sharedlib session / Lead action because project house rules restrict the builder to files inside this repository; Excession never imports `sharedlib`.
Why: Delivers cross-OS, cross-CPU installation in under 60 seconds with plain Python 3.10+ or a standalone binary while upholding D-017 (stdlib-only), D-019 (honest hardware profiling), D-030 (no false signing/VRAM/speed claims), PEP 639 packaging before setuptools' 2027-02-18 cutoff, and Windows default `ExecutionPolicy Restricted` compatibility.
Switch rule: If GitHub retires `macos-15-intel`, fall back to `universal2` on Apple Silicon runners or document the pure-Python wheel for Intel Macs; if `hw.json` gains breaking fields in 0.3/0.5, bump `schema_version` to `2` while keeping v1 readable.
Dissent: gemini initially pushed to complete the `~/swhouse/libs/sharedlib` copy inside Step 1b; deepseek and kimi noted the builder's project-only boundary rule, resolved by recording the explicit sharedlib copy deferral here.
Release: 0.1.
Status: decided.

## D-045 2026-12-02 Step 1b installer, hardware-probe, and CI hardening
Decision: (1) `excession/hwprofile.py` adds ROCm VRAM (`rocm-smi --showmeminfo vram`), Linux 6.2+ DRM accel nodes (`/dev/accel/accel*`, ignoring the bare `/dev/accel` directory) and Google Coral Edge TPU (`/dev/apex_*`), Windows 64-bit `qwMemorySize` display-registry lookup with a `>= 4293918720` (`0xFFF00000`) cap guard on 32-bit `AdapterRAM`, unconditional `unified_memory = (arch == "arm64")` on Windows ARM64, and full-profile comparison excluding `detected_at` in `save_profile()` so OS/Python upgrades refresh `hw.json` even when the hardware fingerprint is unchanged. (2) `install.sh`/`uninstall.sh` and `install.ps1` stamp a managed-launcher marker, refuse to overwrite foreign `exc` launchers (e.g., `pipx`) unless `--force`/`-Force` is passed, never delete foreign launchers on uninstall, and validate that the recorded Python interpreter still exists; `install.ps1` ships `exc.cmd` only (dropping `exc.ps1` because PowerShell resolves `.ps1` before `.cmd` on `PATH` and blocks unsigned `.ps1` shims under default `ExecutionPolicy Restricted`, whereas `exc.cmd` works in both PowerShell and CMD with local `PYTHONPATH` via `setlocal` and batch-safe paths without parenthesized blocks; legacy managed `exc.ps1` files are still cleaned up), writes `exc.cmd` as UTF-8 without BOM (with `chcp 65001` save/restore for non-ASCII install or Python paths), removes managed launchers on `-Uninstall` even when `EXCESSION_BIN_DIR` is outside `$InstallRoot`, and guards the post-install `exc hw` run with `try`/`catch`. (3) `pyproject.toml` uses PEP 639 `license = "Apache-2.0"` and `license-files = ["LICENSE", "NOTICE", "AUTHORS.md"]` (`setuptools>=77.0.0`); CI adds `macos-15-intel` (and optional `windows-11-arm`) plus Windows foreign-launcher, Unicode-path, `PYTHONPATH`, and uninstall assertions; `release.yml` invokes PyInstaller on `excession/__main__.py` with `--paths .` and generates `SHA256SUMS.txt` outside `release-assets/` before moving it in; `test_wheel_builds_and_installs_into_temp_venv` builds from a temp source copy (keeping the repo clean), verifies license files inside the wheel, tries `--no-build-isolation` offline, and never skips in CI. (4) Keep `excession/hwprofile.py` zero-dependency and copy-ready for `~/swhouse/libs/sharedlib/sharedlib/hwprofile.py` (copied by Murat / Claude Code outside the repo boundary per builder rules, D-018).
Why: Review by gemini, deepseek, and kimi caught stale `hw.json` writes on Python/OS upgrades, `pipx` launcher clobbering, Windows `AdapterRAM` 4095 MiB saturation, Windows Unicode/`PYTHONPATH`/uninstall defects, and Linux `/dev/accel` directory matching.
Switch rule: If a future Windows-on-ARM system ships with discrete non-unified VRAM, narrow Windows ARM64 `unified_memory` to exclude discrete PCIe GPUs; if `hwprofile.py` and the `sharedlib` copy drift, add a diff check per D-018.
Dissent: gemini initially asked for zero local wheel skips; kimi noted Python 3.12 offline venvs may lack setuptools, so zero skips is enforced in CI while local runs attempt `--no-build-isolation` and report `ran` vs `skipped` explicitly.
Release: 0.1.
Status: decided.

## D-046 2026-12-07 rename-1: recommend "Brainzooka" as the new language name
Decision: Recommend **Brainzooka** (command `bzk`, extension `.bzk`, domain brainzooka.com, tagline "Brainzooka: point it at the problem."); backups 1. Savantron (`svt`), 2. Brainapult (`bpt`). Evidence table and rename plan (not executed) in `debates/rename-1-decision.md`.
Why: All three pass PyPI/npm/crates/GitHub-user/RDAP (.com/.dev/.ai) lookups run 2026-12-07; Brainzooka best fits Murat's "aggressive, funny, memorable" brief. Smartillery fails: GitHub org "Smartillery" exists since 2014. `brz` rejected (Breezy VCS command).
Switch rule: If USPTO/EUIPO/TÜRKPATENT shows a software-class (9/42) mark for "Brandzooka" or "BrainZooka", switch to Savantron.
Dissent: gemini preferred Smartillery and flagged a "BrainZooka" trivia game; haiku flagged Brandzooka (ad-tech) as confusion risk.
Release: 0.2 (rename not executed; Murat has final say).
Status: decided.

## D-048 2026-12-07 rename-3: the language is renamed Excession → gencai (Murat's order); how it was done
Decision: Name **gencai** (lowercase), command `gencai`, no short alias (`gai` clashes with existing CLI tools and `/etc/gai.conf`), source extension **`.gai`** (not in `/etc/mime.types` on the build machine; no `.gai` language in GitHub Linguist, per claude-code-2/sonnet/gemini reads). Package `excession/` → `gencai/`. Repo launchers live in `bin/gencai` and `bin/gencai.cmd`, because a root file `./gencai` cannot coexist with the `gencai/` package folder. Kept until 0.3.0 with a one-line stderr `note:` (never in JSON mode): `exc` command (root `./exc`, `exc.cmd`, pip script, install.sh alias), `.exc` files, `excession` shim (submodules aliased in `sys.modules`, so `excession.parser is gencai.parser` and `ExcessionError is GencaiError`), `EXCESSION_*` env fallbacks, legacy `~/.config/excession/hw.json` read until the new file exists. Packages `Replaces`/`Breaks`/`Obsoletes` the old names; MSI UpgradeCode unchanged. Repo URLs point at `muratagenc/gencai`; the manual steps (rename the GitHub repo first, APT on Pages, secrets, store IDs) are in `RENAME.md`. Gate: `tests/test_rename_gate.py` allows the old name only in history files, the shim, RENAME.md, and lines marked `rename-compat`. Numbered D-048 because `gencai/packaging.py` already cites D-046/D-047 for Step 1c packaging decisions never written here (D-046 above is rename-1).
Why: Murat's order. Compat for one minor release means scripts, saved profiles and installs from 0.1.0 keep working. `bin/` costs 2 files; the alternative src-layout costs ~15 code sites plus 9 packaging recipes, and breaks `python3 -m gencai` in a checkout.
Switch rule: If Murat wants `./gencai` at the repo root, move the package to `src/gencai/` in its own step. If any Windows user reports two side-by-side installs, add `%LOCALAPPDATA%\excession` cleanup to install.ps1 with a Windows CI test. Remove the shim and the `exc`/`.exc` compat in 0.3.0.
Dissent: claude-code-2 wanted to keep the old GitHub URL until the repo rename (rejected: GitHub redirects; RENAME.md orders the repo rename before the push). deepseek wanted the shim to survive `-W error::DeprecationWarning` (rejected: that flag asks for the error).
Release: first gencai release 0.1.1 (no language change); shim removed in 0.3.0.
Status: decided.

## D-049 2026-12-07 hw-tune-1: `gencai tune`, install-time hw/sw check with opt-in gencai settings (Murat's order)
Decision: Command `gencai tune [--yes|--no|--undo|--show|--json]`, env `GENCAI_TUNE=yes|no`. Precedence: `--no` / `GENCAI_TUNE=no` > `--yes` / `GENCAI_TUNE=yes` > `--json` or `CI` (never asks) > TTY asks > no TTY changes nothing. In a prompt, the default answer and EOF both mean no. Answers are y / N / a(ll) / q(none). **Files:** tune only ever CREATES `tune-NNNN.json` (mode "x", schema_version 1, `created_by`, SHA-256 `checksum`) in the gencai config folder. It never edits, moves or deletes any existing file. `settings.json` belongs to the user and gencai never writes it. Precedence when reading: `GENCAI_WORKERS|GPU|CACHE_DIR` > `settings.json` > newest valid `tune-NNNN.json` > defaults. Bad values (bool for int, out of range, relative path, unknown schema) get one warning each and fall back to the default; they never stop a run (`gencai/settings.py`). Tune never offers a key the user set in settings.json. `--undo` deletes the newest tune file only if its checksum still matches. **0.1 suggestions:** the only applied setting is `workers` (usable CPUs = min(logical, affinity, cgroup cpu.max)), labelled "no effect in 0.1; used from 0.1.1". Everything else is print-only advice: low RAM (Linux MemAvailable, Windows GlobalMemoryStatusEx), low disk (< 1 GiB) at the config, install or cache folder, Python < 3.11 or a non-CPython interpreter, no C compiler (0.3), NVIDIA without nvidia-smi or AMD without rocm-smi (0.5). There are no speed numbers, because SCORECARD §6 has none. **Installers:** `gencai hw --no-overwrite` now creates hw.json only when it is missing, fixing the existing breach of Murat's rule 2 that haiku, deepseek, claude-code-1, claude-code-2 and sonnet all found. install.sh runs tune with `</dev/tty` only when a terminal exists and CI is unset, and otherwise with `</dev/null`, so under `curl | sh` the script is never eaten. A tune failure only warns. A disk gate (need = 2 × copied files + 1 MiB, `GENCAI_MIN_FREE_KB` override, nearest existing parent folder) runs before `rm -rf`/copy in install.sh and install.ps1. pip, deb and snap packages run no root hooks. Instead, the first interactive `gencai run` prints one stderr tip and creates `.tune-hint-shown`. `_resolve_tool` refuses a tool that would resolve only from the current directory.
Why: Every member found the same `save_profile` overwrite and the same stdin hazard; immutable numbered files make "never edit" and "undo" provable by hash instead of by restore logic. Settings that have no effect yet are labelled with the version that uses them, so nobody reads a speed claim into them.
Measurement and switch rule: when P1-5 benchmarks give a `par` speed-up with a 95% CI in SCORECARD.md, tune may quote that number. If any measured `workers` value other than usable CPUs is faster, change the suggested value. If the Windows PowerShell probe times out at 2 s in Windows CI (haiku's hypothesis, not yet measured), raise TOOL_TIMEOUT_SEC for that one call.
Rule 2: The TTY-aware default-no yes/all/none prompt and the create-only numbered file with checksum undo are generic. Mark them copy-ready and copy them into sharedlib, with tests, in a separate sharedlib session (gencai stays stdlib-only and never imports sharedlib). The hardware probes and suggestions stay in gencai.
Dissent: claude-code-2 and claude-code-1 wanted a manifest file. Rejected: a manifest is a file tune would have to edit, and the filename pattern plus the in-file checksum does the same job. gemini wanted a cache_dir relocation setting. Deferred to the step that adds a cache, because 0.1 has no cache, so today it is advice only.
Status: decided.

## D-050 2026-12-07 perf-1: measure first; typed arithmetic lowering is optimization 1; build order for 0.1.1
Decision: (1) `tools/bench.py` + `gencai/benchstats.py` (stdlib): fresh process per run, paired alternating gencai/CPython runs, geomean of ratios, 95% percentile bootstrap CI on log ratios (10 000 resamples, seed 0); `--quick` = 3 runs, no claims. Kalibera & Jones (ISMM 2013, doi:10.1145/2464157.2464160) is cited for process-level repetition only. Every benchmark must print output identical to its CPython reference or the runner stops. (2) Optimization 1 in codegen: Float `+ - *` → plain BinOp (identical IEEE-754 result to the helper); Int `+ - *` → inline `MIN <= (_exc_t := a op b) <= MAX` with `_exc_check_i64` only on overflow (same E030 span); `_exc_copy` elided when the checker type is Int/Float/Bool/Str (never Any/Unknown/List/Record/Money/Qty). Measured B2: 18.97× [18.65, 19.27] → 8.06× [7.86, 8.30] vs CPython. (3) Build order for the rest of perf-1: Float `/` and `div`/`mod` inline zero check preserving left-to-right evaluation; `List[scalar]` index fast path (sonnet's aliasing rule: only when later index has no calls); B1, B3 (B3 written first to see if 0.1 can express trees), B4, L2, L3; compile cache keyed on sha256(source) + file path + `__version__` + sha256 of compiler sources + `importlib.util.MAGIC_NUMBER` + check flags, marshal, 0700 dir, atomic `os.replace`, diagnostics never cached, disabled for L3 cold and tests; lexer table hoisting; lazy imports; then `par`. (4) `par` 0.1.1 constraints (accepted from sonnet/deepseek/gemini): `GencaiError.__reduce__` + timeout test; records cross processes via a registry-based `ExcRecord.__reduce__`, fork AND spawn tests; `reduce` runs in parallel only for `min`/`max`, other folds are parallel map + sequential fold in the parent; report the lowest-index error; purity check rejects reads of top-level vars, `print`, and `Any`. (5) Checks-off rows: bench-only internal codegen flag, never a CLI flag or env var. (6) Version: bumped to 0.1.1 in the final perf-1 step, `pyproject.toml` made `dynamic` from `gencai/__init__.py` with a test that they agree.
Why: measured, not assumed: helper call 97 ns vs 15 ns native float add; B2 profile was dominated by helpers. The lexer only moves L3, so it goes last.
Measurement and switch rule: budget ≤ 1.5× geomean / ≤ 3× per task is NOT met (B2 8.06×). If, after the `/` and index fast paths, geomean over B1–B4 is still > 3×, 0.1.1 publishes the honest rows and the 0.1.1 target becomes "≥ 2× better than 0.1.0 on every B-task"; the 1.5× budget moves to 0.3 (typed→C). If any golden/seeded output changes, the optimization is reverted.
Rule 2: `benchstats` (geomean, bootstrap CI, paired ratios) is generic: copy-ready, to be copied into sharedlib with its tests in a sharedlib session (gencai never imports sharedlib). Typed lowering, copy elision and the compile cache are gencai-specific and stay.
Dissent: haiku wanted `par` cut from 0.1.1 (rejected: VISION/ROADMAP item; it stays, last in order). deepseek wanted Money/Quantity literal hoisting early (deferred: no B-task uses Money; revisit with L2). gemini wanted a hierarchical bootstrap (deferred: one timing per process now, so flat resampling over processes is the right level; add when in-process iterations are recorded).
Status: decided. Approved by Murat (2026-12-07): switch rule.

## D-051 2026-12-07 perf-1 step 2: inline `/` `div` `mod`, scalar index fast paths, fresh-value copy elision, compile cache, version 0.1.1; `par` moves to perf-2 inside 0.1.1
Decision: (1) Codegen (all behind checker types; unknown/Any/Money/Qty keep the helpers): Float `/` and Int `div`/`mod` inline with E031 zero check and Int E030 range check, left operand evaluated first; `List[scalar]` index reads and stores inline with `0 <= i < len(s)` and the E050 helper only on failure; read-only intermediates (`m[i][j]`, `ps[i].x`) use the live slot only when no call can run after the slot is taken (sonnet's aliasing rule); `ExcRecord.__init__` no longer copies (generated code already copies every non-fresh argument); values that are already fresh (user-fn results, constructors, list literals, copying index reads) are not copied again; `List[scalar]` copies are shallow (`_exc_copy_flat`); list/record arguments to user functions that never write a top-level `var` (transitively) are passed without a copy (parameters are immutable, E011). (2) Compile cache `gencai/compcache.py`: marshal of the code object of programs that passed every check, key = sha256(format, version, sha256 of compiler sources, `sys.implementation.cache_tag`, `importlib.util.MAGIC_NUMBER`, check mode, file path, source); folder = `cache_dir` setting / `GENCAI_CACHE_DIR` / user cache, subfolder `compile`, must be user-owned and not group/other-writable; atomic `os.replace`; any load error recompiles; `GENCAI_CACHE=off` (tests and cold benchmarks); `gencai check` never uses it. (3) Startup: lazy imports in `__main__`/`compiler` (a cache hit never imports parser/checker/codegen); lexer operator tables hoisted. (4) Benchmarks B1 n-body, B3 binary-trees, B4 fannkuch-redux, L2 interop, L3 cold `gencai check` 1 000 / 5 000 lines added; all print exactly what their CPython references print. B3 is expressed directly (`record Node` with `kids: List[Node]`, empty list = leaf); no arena encoding needed. B1 calls `math.sqrt` through `use python` (2 interop calls per pair per step), labelled in SCORECARD. (5) `GencaiError.__reduce__` (first `par` prerequisite; sonnet's hang hypothesis reproduced: unpickling raised AttributeError). (6) Version 0.1.1 in one place: `gencai/__init__.py`; `pyproject.toml` uses `dynamic = ["version"]`; `bump-version` edits only `__init__.py`; test guards it. (7) `par` (P1-6) and the checks-off rows are built in a second session, perf-2, before 0.1.1 is released; no tag until then.
Why: measured. B-task geomean vs CPython (fresh process, cache off, n=10): 30.17× at 7a32d35 → 2.92× [per-task CIs in SCORECARD §6]; B3 117× → 2.92× (the double copy made nested records O(depth·size), gemini's prediction confirmed). Every optimization is pinned by pre-perf outputs (tests/test_perf.py `_BASELINE_CASES`, produced by the 7a32d35 compiler) plus all golden/seeded tests.
Measurement and switch rule: the D-050 trigger (geomean > 3×) did not fire (2.92×), but the budget is still NOT met (geomean > 1.5×; B4 3.06× > 3× cap). perf-2 profiles the next hot spot first (B4: 25.8 M `len()` calls from inline bounds checks, ~23% of profiled time; candidate: hoist `len` for loop-invariant lists). If at the end of perf-2 the budget is still not met, 0.1.1 is released with the honest rows and the 1.5× budget moves to 0.3, as Murat approved for D-050. If any golden/seeded/baseline output changes, the optimization is reverted. If the cache ever serves a stale result (any report), it is turned off by default until the key is fixed.
Rule 2: `benchstats` stays copy-ready for sharedlib (D-050). The compile cache's key/atomic-store/private-folder pattern is generic (a content-addressed, owner-checked, atomic file cache): copy-ready for sharedlib with its tests in a sharedlib session; gencai keeps its own copy (stdlib-only, never imports sharedlib). Codegen lowering and copy elision are gencai-specific.
Dissent: haiku's "cut par from 0.1.1" is honoured only as scheduling (par moves to perf-2, still in 0.1.1, not dropped). The readonly-callee borrow is the newest and least reviewed elision; claude-code-1 is assigned to review it with the cache.
Status: decided.

## D-052 2026-12-07 publish-1: automatic PyPI + Snap Store publishing; stable gencai download names; .msi and .rpm in every release
Status: decided (leader opus, Murat's order).
Decision:
1. **`publish.yml`** is a top-level workflow on `workflow_run` of release.yml (success, `push` event, head_branch `v*`)
   plus `workflow_dispatch` (`tag`, `target: testpypi|pypi`). Not `on: release` (a GITHUB_TOKEN-created release fires
   no workflow) and not `workflow_call` (PyPI trusted publishing checks the top-level file name). Names from
   `tools/setup-publishing.sh` kept: `publish.yml`, environment `pypi` (+ `testpypi`), secret `SNAPCRAFT_STORE_CREDENTIALS`.
2. **PyPI:** trusted publishing (OIDC), `id-token: write` on the `pypi` job only, no token anywhere. The job downloads the
   release's own `gencai-$V-py3-none-any.whl` + `gencai-$V.tar.gz` + `SHA256SUMS.txt` (`gh release download`), requires
   exactly 2 `sha256sum -c` OKs, never rebuilds; `skip-existing: true` makes re-runs safe. Gate: repository variable
   `PYPI_PUBLISH == 'true'` (OIDC has no secret to test); otherwise a separate job prints a `::notice::`.
3. **Snap:** native builds on `ubuntu-24.04` + `ubuntu-24.04-arm` (`snapcore/action-build`, no Launchpad remote-build),
   smoke test of the installed strict snap (hello, interop, money E040, `hw --no-save` with plugs unconnected), upload with
   `snapcore/action-publish`. Channels: `edge` always; `edge,stable` only for a workflow_run of a numeric `vX.Y.Z` tag
   (the same rule tools/release.sh enforces, so today every release reaches stable; manual runs never do). Secret checked
   in a step `env` (secrets are not allowed in `if:`); missing → notice. `snapcraft list-revisions` match on version+arch
   → skip. snapcraft.yaml fixed: `platforms:` (core24), `plugin: nil`, `stage-packages: [python3]` (decimal lives in
   libpython3.12-stdlib), plugs `home` (auto) + `hardware-observe` + `system-observe` (manual; Store auto-connect request
   is an owner step). No `opengl` (hwprofile reads no GL). No code change for config dirs: snapd sets HOME=$SNAP_USER_DATA.
4. **Downloads:** OS downloads have stable unversioned names so `releases/latest/download/<name>` never goes stale:
   `gencai-windows-{x64,arm64}.{msi,zip}`, `gencai-macos-{arm64,x86_64}.{pkg,tar.gz}`, `gencai-linux-{x86_64,arm64}.tar.gz`,
   `gencai-linux-{amd64,arm64}.deb`, `gencai-linux-noarch.rpm`; wheel/sdist keep PEP 427/625 versioned names. Uploaded
   once (no duplicate versioned copies; the tag path and SHA256SUMS.txt carry the version). `.msi` via WiX 4.0.5 with
   install → run → PATH check → uninstall → PATH-gone test on Windows; `.rpm` via rpmbuild from `git archive` with a
   cpio-extract smoke test. Release fails if any required asset is missing or any `exc-*`/`excession*` asset exists.
   Scoop/winget/Chocolatey manifests and `release_hashes()` follow the new names.
5. Fixed a release blocker found in review (gemini): `gencai.packaging build-deb` read the deleted `debian/exc.1`
   and crashed (reproduced: FileNotFoundError), so every Linux release job would have failed. Now `gencai.1`,
   `_gencai`, `vendor_completions.d/gencai.fish`; `_exc` zsh names fixed in rpm/AUR/Launchpad recipes.
Why: outcome first. Every store channel skips with a notice until Murat's one-time steps (RENAME.md step 6) are done,
so the first tag push cannot fail on a missing account. Tests: tests/test_publish.py (14 tests, stdlib only).
Unverified until the first CI run (no rpmbuild/wix/snapcraft on this machine): the WiX, rpmbuild and snap steps,
and that `workflow_run.head_branch` holds the tag name.
Switch rule: if the first tagged run shows `head_branch` empty for tags, resolve the tag with
`git tag --points-at $head_sha`. If `snapcraft list-revisions` output differs from the awk match, switch to
`snapcraft upload` and treat "already uploaded" as success. If the Store refuses auto-connect, keep the manual plugs
and add the `snap connect` hint to `gencai hw` output when SNAP is set. Pin actions/* by SHA in the next CI-hardening step.
Dissent: haiku wanted the rename/.msi in a separate commit (rejected: the asset-name test needs both sides together).
claude-code-1 wanted each asset uploaded twice with versioned + unversioned names (rejected: doubles release size).
claude-code-2 wanted a `$SNAP_USER_DATA` fallback in settings (rejected: snapd already sets HOME for strict snaps).
Rule 2 (sharedlib): **No.** Workflows, recipes and the asset-name test are gencai release infrastructure, not generic
algorithms; checksum checking is `sha256sum -c`.
Follow-up (2026-12-07, publish-1 plan items 2/3/4/6, leader [opus]): Status: decided.
- Action pins checked with `git ls-remote` against upstream: each pinned SHA equals the peeled commit of its tag
  (`pypa/gh-action-pypi-publish` v1.12.4 = 76f52bc8…, `snapcore/action-build` v1.3.0 = 3bdaa03e…,
  `snapcore/action-publish` v1.2.0 = 214b86e5…). A second member still confirms (never self-graded).
- Flaky `test_no_speed_numbers_in_messages`: the core-count hypothesis was wrong. Reproduced (hit on run 15 of 200):
  a random temp folder such as `/tmp/tmpk2x2lt7a` contains "2x", and the regex had no word boundary. Fixed in the
  test (boundaries both sides, fixed `tmpk2x2…` path every run, cores 1/8/64): 50/50 runs pass. No product change.
- `tools/validate-yaml.py --require` (or GENCAI_REQUIRE_YAML=1): a missing PyYAML, a parse error or zero files fails.
  tests.yml has a `workflow-yaml` job that installs PyYAML, validates the workflows and self-tests a broken file.
  packaging/*.yaml are `@VERSION@` templates and only parse after rendering, so CI validates the workflows only.
- Snap smoke test now also runs `gencai hw` with a save and a second `run` (compile cache), and requires `hw.json`
  (schema_version 1) under `$HOME/snap/gencai`. Switch rule (dispute 3): if that step fails in CI, add the
  `$SNAP_USER_DATA` fallback to settings/hwprofile config dirs.

## D-053 2026-12-14 hw-fix-1: the 8 gov-1 fixes, tools/run-tests.sh, lazy tune tip
Status: decided (leader opus; scope fixed by gov-1 ruling A).
Why: gov-1 found that tune wrote into the config folder, cost ~12 ms per interactive run, could write under --json,
treated CI=0 as CI, left half files, applied tune values on other hardware, and that install.sh could rm -rf a user folder.
Decision:
1. **Tip marker** `.tune-hint-shown` lives in the cache folder (`settings.cache_root`: GENCAI_CACHE_DIR, else
   LOCALAPPDATA / XDG_CACHE_HOME). The config folder is only read, never created. Unwritable cache: no crash (tip may repeat).
2. **Lazy tune import:** `__main__._maybe_tune_hint` checks CI, GENCAI_TUNE and the marker (one stat) through
   `gencai.settings`, and imports `gencai.tune` only if the tip may still be due. To fit the 1 ms target, `settings`
   now imports `hashlib` lazily and uses `sys.platform` instead of `platform`. Interactive run with the marker present:
   12.235 ms → 0.287 ms median, n=7, fake TTYs (SCORECARD §6). Target ≤ 1 ms: met. The non-TTY path was already free.
3. **`--json` never writes:** it comes first in `_mode` and the JSON branch has no write. `--undo --json` is refused
   (rc 1, JSON error) because removing a file is a write. `--show --json` prints JSON. `main_tune` errors under
   `--json` print `{"error", "written": null}` to stdout with rc 1. Without `--json` the error rc stays 0.
4. **CI:** `settings.is_ci`. CI counts unless trimmed and lower-cased it is "", "0", "false" or "no". Used by `_mode`,
   `first_run_hint` and `__main__`. `install.sh` uses the same rule through `case`.
5. **Partial write:** the file is opened with "x". On an OSError the `with` closes it, then it is unlinked, and the
   OSError says "removed the half-written …" or "could NOT remove … delete it yourself". `run_tune` prints the error
   and returns 1. Rejected: tmp + `os.replace` (sonnet, claude-code-2), because `os.replace` overwrites, which breaks
   D-049's "never replaces an existing file".
6. **Fingerprint and merge:** `write_tune_file` records `hardware_fingerprint`. `load_settings(..., fingerprint=)`:
   tune passes the live one, and the runtime reads hw.json (pure JSON, no probe, only if tune files exist). A file
   whose fingerprint does not match, or that has none, is skipped with a warning. If the current fingerprint is
   unknown, files apply ("unknown is never changed", gov-1 C). All valid files merge oldest→newest by NNNN, so the
   newest wins each key. Order comes from NNNN, not mtime or `written_at` (NNNN is monotonic by construction and
   survives copying). `user_keys` includes GENCAI_* env (gemini).
7. **install.sh:** a non-empty DATA_DIR without `gencai/__init__.py` is refused before any change, and the `rm -rf`
   runs only if `gencai/__init__.py` exists (which also covers $HOME and /).
8. **GPU test:** the fake `which` returns `/usr/bin/nvidia-smi`. Mutation check: forcing `nvidia_smi=False` fails the
   new test, while the old assertion passed (it was vacuous).
E. **tools/run-tests.sh** (bash, pipefail, rc captured) prints "tests: N ran, S skipped; result; rc". It is non-zero on
   failure, and when 0 tests ran. It is tested against a temp failing suite.
9. **Follow-up after review (gemini-carbon):** `first_run_hint` returned early when tune files existed and never
   wrote the marker, so a machine tuned at install imported `gencai.tune` on every interactive run. Now the marker
   is written (silently, no tip) in that case too. A `tune_files` check in `__main__` was rejected: a directory
   listing on every run instead of a one-time write. Tuned, no marker, fake TTYs: 12.244 → 0.266 ms median, n=7 (SCORECARD §6).
10. **uninstall.sh** (pulled in from hw-live-1; same data-loss class as item 7): a non-empty DATA_DIR without
   `gencai/__init__.py` is refused (rc 1) before any change, launchers included; an empty one is `rmdir`-ed.
11. "Newest" = NNNN, checked by a test where the newer file has the older mtime. The marker ignores a `cache_dir`
   from settings.json (SPEC §10); at worst the tip shows once more.
Evidence: tests/test_hwfix.py, 29 tests. Run on a clean b9df02f checkout with today's test files:
| item | test(s) | b9df02f | HEAD |
|---|---|---|---|
| 1 marker in cache | marker_in_cache_dir…, existing_config_dir_byte_identical | FAIL, FAIL | PASS |
| 1 robustness | unwritable_cache_does_not_break_run | pass (by design) | PASS |
| 2 lazy import | marker_present_skips_tune_import, ci_skips_tune_import | FAIL, FAIL | PASS |
| 9 marker when tuned | tune_files_present_writes_marker_once | FAIL (also FAIL on the pre-fix hw-fix-1 tree) | PASS |
| 3 --json | json_never_writes (7 subtests), json_error_path…, json_undo_refuses… | FAIL ×7, FAIL, FAIL | PASS |
| 4 CI | ci_values (7 falsy subtests), install_sh_ci_check | FAIL ×7, FAIL | PASS |
| 5 partial write | write_error_removes_half_file, run_reports_failed_save_nonzero | FAIL, FAIL | PASS |
| 6 fingerprint/merge | 6 tests (written…, mismatch…, runtime_uses_hw_json…, unknown…, key_a_then_key_b…, user_caps…) | 5 ERROR, 1 FAIL | PASS |
| 11 NNNN not mtime | newest_is_file_number_not_mtime | ERROR (no fingerprint= arg; guard, not failing-first) | PASS |
| 7 install.sh | refuses_folder_with_user_files, refuses_non_empty… / upgrade_over_real_install (control) | FAIL, FAIL / pass | PASS |
| 10 uninstall.sh | refuses_folder_with_user_file / removes_real_install, missing_folder_is_fine (controls) | FAIL / pass, pass | PASS |
| 8 GPU | nvidia_driver_present_not_vacuous | pass (non-vacuous shown by mutation: forced nvidia_smi=False → FAIL) | PASS |
| E run-tests.sh | script_fails_on_failing_suite | pass (tool is new; checked against a failing temp suite) | PASS |
Full suite: tools/run-tests.sh → "tests: 190 ran, 0 skipped; result: OK; rc=0" (leader's run; self-graded until
claude-code-1 reproduces it).
Known gaps (constraints, not vetoes): macOS free RAM → hw-live-1 (gov-1). The run path trusts hw.json's fingerprint,
so if hardware changes and hw.json is not refreshed, old tune values still apply → the hw-live-1 per-run fingerprint
check (gov-1 C budget) closes this. (`uninstall.sh` guard: done here, item 10.) The `install.ps1` guard needs parity (gemini) → publish-1b.
Shared library (rule 2): `is_ci` (env-flag truthiness) and the "close, unlink, report" partial-write pattern are generic.
Answer: yes, copy both INTO sharedlib with tests (gencai never imports sharedlib, D-017/D-018). This is a builder task
for the next sharedlib session; nothing outside gencai changed in this step.
Dissent: sonnet / claude-code-2 preferred atomic tmp+replace (rejected above). sonnet wanted an `__author__` check in
install.sh (not for 0.1.1; `__init__.py` presence is the brief's rule). sonnet / claude-code-2 wanted mtime or
`written_at` ordering (rejected: NNNN, item 11). claude-code-2 wanted an explicit `$HOME` refusal (covered: non-empty
$HOME fails the guard). sonnet wanted flush/fsync fault injection (not for 0.1.1; close errors are inside the `try`).


## D-054 2026-12-14 rename-4: back to Excession (owner decision)
Status: decided by Murat A. Genc (owner); executed by Claude Code, not re-debated (owner decisions are fixed).
Why: Murat A. Genc chose to keep the original name ("we must stick with the language name excession, remove gai").
Decision: the language is **Excession** again. Command `exc`, source files `.exc`, `exc FILE.exc` runs a program,
Python/store package `excession`, repository muratagenc/excession. "gencai" and `.gai` are removed with no aliases
(nobody outside the project used them; 0.1.0 was released as Excession). The D-048 compatibility layer (deprecated
`exc`/`.exc` notes, `excession` shim package, legacy config/data folders, Replaces/Obsoletes package lines) is removed
because it would now point at itself. tests/test_rename_gate.py now guards the dropped name instead.
History files (decisions.md, CHANGELOG.md, debates/, reports/, bench/results/) keep the names they were written with.

## D-055 2026-12-14 native-1: Excession compiles to native code through C; first measured rows vs C
Status: decided by [opus] (team leader) on the native-1 debate; implements Murat's orders of 2026-12-14 ("faster than C now",
"compiled language", "optimize parameter"). Built and measured in this session; verification assigned to a different member.
Why: the owner order fixes the goal; the team decided how. The six members agreed on byte-identical output, FMA off, floored
`div`/`mod`, checked Int64, shortest-repr float printing, scaled inputs timed as binaries, paired-ratio gate; all adopted.
Decision:
1. **Execution model.** `exc FILE.exc` = compile to C (excession/cgen.py) -> system C compiler -> native executable (cached
   in the user cache, key = source + compiler fingerprint + cc identity + flags + OS/arch + CPU id for `-O max`) -> run.
   `exc build FILE.exc [-o OUT]` writes the executable. The Python-hosted path is the bootstrap compiler and a temporary
   fallback for features not yet native (money/units, `use python` other than `math`, Str methods, untyped generics),
   shown by `--verbose`; `--backend=native` turns the fallback into error E060. No C compiler -> stderr note every run
   (never silent) + the bootstrap path; INSTALL.md says how to get one per OS.
2. **Semantics identical to the bootstrap path (D-007, D-033).** `-std=c11 -ffp-contract=off` at every level, never
   fast-math (measured: gcc's GNU-mode default contracts B1/B2 to FMA and changes their last digits); Python-repr float
   printing (500 019 random/edge doubles, 0 mismatches); checked Int64 (`__builtin_*_overflow`, portable fallback);
   floored `div`/`mod`; E031 on zero divisors; `math` whitelist mapped to libm with domain checks. Any runtime error or
   possible divergence stops the native program; `exc` then replays the program on the bootstrap path and prints only the
   output not yet printed plus the exact diagnostic. Calls are sequenced left to right (A-normal form for calls).
   Values from `use python "math"` must match their typed slot exactly, else the program stays on the bootstrap path (E052
   is a run-time check there) -- found by the SPEC golden test.
3. **Speed levers in native-1:** arena allocation; a loop body whose allocations provably cannot escape (no heap value
   stored outside it, no outer list growth, only read-only callees) releases its arena memory each iteration; list header
   and first items in one block; read-only-callee copy elision (D-051); strict aliasing on.
   `-O debug|default|max` (aliases `-O0`, `-O1`/`-O2`, `-O3`): debug = -O0 -g, default = -O2, max = -O3 -march=native
   -fno-math-errno -funroll-loops (this CPU only; retried without -march=native if the compiler lacks it).
4. **Benchmarks vs C** (`tools/bench.py --vs-c` -> tools/bench_vs_c.py): plain C references bench/c/*.c (same algorithm,
   written for this project), scaled inputs (B1 5M steps, B2 n=2000, B3 depth 18, B4 n=10), outputs verified before timing,
   interleaved rotating runs, paired bootstrap CI. Rows: C -O2, C -O3 -march=native, C with exactly `-O max`'s optimizer
   flags (control), and for B3 a pool-allocator C control. "Faster than C" only where the CI upper bound < 1.
   Result 2026-12-14 (SCORECARD §6): faster than C on **B3** (0.52x C -O2 malloc) and **B4** (0.87-0.90x, also vs C with
   identical flags); slower on B1 (1.13x) and B2 (1.09x); B3 is 4.4x SLOWER than the pool-allocator C control.
   Single-thread only: native-1 has no parallel loops.
5. **Speed gate v1** (tools/speed_gate.py, CI job `speed-gate`): gates paired Excession/C ratios from the same job against
   bench/baseline-vs-c.json; fails when a ratio's CI low bound is > 1.10x baseline or a won row's CI low bound >= 1.
   On a different CPU model: 1.25x and only wins with >= 20% margin are guarded.
6. Toolchain (owner: no silent fallback): install.sh / install.ps1 look for cc/gcc/clang and, if none, print the exact
   per-OS install command (apt/dnf/pacman, `xcode-select --install`, `winget install LLVM.LLVM`); they never install a
   compiler without asking. Native-2: offer to run that command with a yes/no prompt (TTY only, default no, D-049 rules).
7. Rule 2 (shared library): the float-repr routine, overflow-checked arithmetic and the bootstrap/paired-ratio gate
   are generic -> candidates to copy into sharedlib (copied, never imported, D-017); not done in this step.
Dissent: [sonnet]/[gemini-carbon] wanted tiny programs kept on the bootstrap path to avoid ~0.1-0.3 s first compile;
rejected by the owner's "compiled language" order (the cache makes later runs native and fast).
[claude-code-2] wanted all-core rows in this step; deferred to native-2 because native-1 measured single-thread first.
Switch rule: if a CI speed-gate run fails on noise alone (re-run passes, no code change) twice in a row, widen the
same-machine threshold to 1.15 and record it here; when native-2 adds a runner-class baseline, use it at full strictness.
Next levers (native-2): bounds-check hoisting and list-of-records flattening (B1, B2), pool-style tree allocation
(B3 vs pool C), deterministic parallel loops with fixed chunking (all-core rows, C1), MSVC `cl`, Money in C.

## D-056 2026-12-14 native-1 close-out: corrected B4 reference, control rows, random-expression differential test
Status: decided by [opus] (team leader), plan steps 2, 3, 4 and 6 of the native-1 synthesis. The build is not yet verified
by another member (step 1, [claude-code-1]), so native-1 is not committed yet (step 5).
Why: a "faster than C" row only counts when the C side is a fair comparison. B4 profiling (reports/native-1-b4.md) found
that our C reference stored 32-bit `int` elements where Excession's Int is 64-bit.
Decision:
1. **B4 C reference uses `int64_t` elements** (bench/c/b4_fannkuch.c); `-DINT32` keeps the old build as a control row.
   Result (n=11): Excession `-O default` ties C -O2 (0.989×, CI [0.968, 1.001]); the native-1 `-O default` B4 rows are
   withdrawn in SCORECARD §6b. `-O max` stays faster: 0.902× C -O2, 0.916× C with identical `-O max` flags. The cause is
   gcc's `-funroll-loops` (Excession without it = C, about 178 ms). The claim stands, labelled as a gcc-13.3 measurement
   that depends on the compiler.
2. **Control rows** in tools/bench_vs_c.py: C `-O3 -march=native -ffast-math` on every task (verified within 1e-6
   relative, not identical) and B4 32-bit. Control rows are published but never count as "faster than C" and never
   trigger the speed gate's lost-win rule (`"control": true`). B2 fast-math C is 4.4× faster than Excession
   (vectorised reassociated sums). Excession keeps identical output and no fast-math (D-055).
3. **Gate baseline regenerated** from bench/results/2026-12-14-native1-closeout-vs-c.json. Against the old baseline the
   gate reported exactly one lost win: `b4_fannkuch:exc_default/c_O3_native_maxflags` 0.951× -> 1.004×. The Excession code
   did not change; the old comparison was unfair in Excession's favour. Murat's approval rule for lost rows is applied by
   flagging it to him here and in the session report, without waiting (decision mandate).
4. **Random-expression differential test** (tests/test_native.py `NativeRandomExpressionTests`, sonnet's proposal): 24
   programs with a fixed seed, typed Int/Float expressions over runtime `let` values with negatives and Int64-limit values;
   both paths must match output, error codes and rendered errors; the generator must produce both clean and failing runs.
5. **native-2 brief queued** (debates/queued/native-2-brief.md): 2a bounds-check hoisting and flat lists, 2b pool-style
   trees, 2c deterministic all-core loops, 2d MSVC and Money in C.
Rule 2 (shared library): no new generic algorithm in this step. The random-program generator is Excession-specific. The
D-055 candidates (float repr, checked arithmetic, ratio gate) are still to be copied in a separate sharedlib session.
Dissent: none recorded; nobody has verified this yet.
Switch rule: if claude-code-1's run (or a clang row) shows B4 `-O max` CI upper bound >= 1, the B4 claim is withdrawn
until native-2a lands.

## D-057 2026-12-14 native-2a: the lever is check cost, not bounds checks (measured); B4 faster than C at -O2
Status: decided by [opus] (team leader), native-2 brief lever (a), owner order "faster than C NOW".
Why: ablation of the generated C before writing any prover (claude-code-1: "profile first"). Each check was removed in
turn on the scaled benchmarks (gcc 13.3 -O2, best of 7, ratio vs C -O2):
- **B2:** all bounds checks off 1.11 → 1.09; `xfdiv` zero test off → 1.02.
- **B1:** `xm1` on sqrt off → 1.05; all checks off → 1.00.
- **B4:** all bounds checks off → 0.964.
- Checked `xadd`/`xsub` and a `cold` `xfail`: 0%.
Bounds checks are 1-4%. The float checks were the gap, through the encoding of the check: ucomisd's jp+je pair.
Decision:
1. `xfdiv` tests `b == ±0.0` as `(bits << 1) == 0` after the divide (exact: Python raises E031 for both zeros).
2. `math.sqrt` uses `xsqrt`: fails only for `x < 0`. -0.0, nan and inf pass through as in Python.
3. A loop whose body cannot allocate gets no region mark (`alloc_free`, `find_scalar_fns` greatest fixed point;
   gemini-hydrogen's point). B2 now has 0 marks and B4 has 1 (the `var perm = perm1` loop).
4. The runtime compiles cleanly with `-Wall -Werror` (`XUNUSED`, one statement per `if`; gemini-hydrogen's point).
Result (n=11, bench/results/2026-12-14-native2a-vs-c.json; exc -O2 / C -O2):
- **B1:** 1.021 [1.018, 1.023]
- **B2:** 1.023 [1.021, 1.026]
- **B3:** 0.555 (pool C 4.3-4.6×)
- **B4:** **0.975 [0.964, 0.984], faster than C** (new won row; `-O max` 0.900)
Speed gate vs the native-1 close-out: pass, 40 rows.
Negative results, recorded so nobody repeats them:
- A sticky error flag is slower (1.14-1.24): the global stores cost more than the branch.
- Strip-mining B2's `eval_a` into blocks of 4 emits `divpd` but measures 1.13 (no gain at -O2 on Zen 3).
- `-fno-math-errno`, `-O3` at the default level: ±0.5%.
- With all checks removed, B1 and B2 only reach 1.00-1.01: single-thread scalar float code is at parity with C.
Rejected:
- Bounds-check hoisting/loop versioning as the main 2a lever: worth ≤1% on B1/B2. It moves to a later 2a step for
  B4 only, worth about 3.5% there.
- Size-class free lists for B3: B3 already has O(1) release per iteration; the gap to pool C is node size and
  allocation count. gemini-hydrogen's plan (static empty-leaf node, node + kids list in one allocation) is the 2b design.
How the brief's ≤1.0 target is met for B1/B2 (mandate: never "open"):
- **B2:** through lever (c), deterministic all-core loops. Its rows are reported as all-core vs pthreads C, as the
  owner's rule requires.
- **B1:** through a record-of-scalars structure-of-arrays layout (flat lists, hypothesis H-2a-SoA: lets gcc SLP the 3
  axes; the C reference is array-of-structs). It is tested next session by hand-written C first, as here.
Switch rule: if the SoA hand-test is not below 0.98× C -O2, B1 single-thread goes to the asm/SIMD lever (owner order,
with portable fallback).
Rule 2 (shared library): no. These are code-generation details of Excession's C back end.
Dissent: gemini-hydrogen predicted ~1.00× parity for B1/B2. Measured 1.02; correct in substance.

## D-058 2026-12-14 native-2: familiar gcc flags on `exc` and `exc build` (owner order 23:50)
Status: decided by [opus].
Decision:
- Flags and their gcc meanings: `-O0 -O1 -O2 -O3 -Os -Ofast`, `-march=X`, `-mtune=X`, `-g`, `-Wall`, `-Werror`,
  `-o FILE`, `-j N`, `-v`. They are split off argv before argparse (`split_gcc_flags`), because argparse reads
  `-march` as `-m arch`.
- `-O max` and `--optimize` stay as aliases.
- **Behaviour change:** `-O3` is gcc's `-O3`. It used to mean `max`.
- `-o` on `exc FILE.exc` builds and does not run (gcc's meaning).
- `-Ofast` is the only flag that may change results. It prints a note, and `native.LEVELS` and the
  no-fast-math test are unchanged.
- `-Wall`/`-Werror` drop the default `-w`.
- `-j N` is accepted and validated, and is used from native-2c.
- `-march=` values must match `[A-Za-z0-9_.+-]`. The cache key covers every effective flag.
- `exc --help` says `exc` and lists the flags.
Why: owner order. Tests: tests/test_native2.py (a table-driven flag test, both CLI forms, `-Wall -Werror` on every
benchmark and example, and the `-Ofast` note).
Rule 2: no. CLI parsing specific to exc.
Dissent: none.


## D-059 2026-12-15 native-2b: B3 one block per node + shared constant records (2.2x faster), speed gate tightened, B1 to the SIMD lever
Status: decided by [opus] (team leader), native-2 brief lever (b) + synthesis plan steps 3-5. Not yet verified by
another member (claude-code-1 asked to); not committed.
Why: hand ablation of the generated B3 C before changing cgen (reports/native-2b.md §1). Shared static leaf
0.69 → 0.42 s; node + kids in one block → 0.33 s; pointer-bump arena a further ~10%. Free lists were not needed (D-057).
Decision (B3, exact under `exc FILE` and standalone `exc build`):
1. Pointer-bump arena (`xa_p`/`xa_end`; the mark stores both): all programs.
2. `find_frozen_records`: a record type is frozen when no assignment and no `append`/`pop` has a target path through
   a value of that type. A frozen record built from literals only (scalars, plain text, `[]`) is one static object
   (`shared_record`): values have no identity (D-033), so sharing is invisible. Copies stay ordinary arena copies.
3. A record's list-literal fields are allocated in the record's own block (`xl_in`); growing them later works as
   before (len == cap → new data block).
Result (n=11, bench/results/2026-12-15-native2b-vs-c.json; exc -O2):
- **B3:** 0.555 → **0.240×** malloc C -O2. Pool C control: 4.55 → **2.08×** (`-O max` 1.76×). **Target (< 1.0× pool C)
  NOT met.**
- B1 1.020, B2 1.022: unchanged.
- **B4:** 0.990 [0.982, 0.996]. A B4-only rerun gave 0.997 [0.992, 1.003]. An A/B of old vs new arena on B4 is within
  0.2% (21 runs), so this is run-to-run variance of a thin margin, not a regression. The -O2 B4 win is fragile;
  `-O max` 0.91× holds in every run.
Speed gate (tools/speed_gate.py, plan step 3):
- Rule 2 on the same machine now fails when the CI **upper** bound is ≥ 1.
- On another CPU, every win is checked, and a clear loss (CI lower ≥ 1) fails.
- Tests: a synthetic row with upper 1.02 fails; B4's 0.975 win is protected on another CPU.
- vs the committed baseline: pass (40 rows). vs the native-2a run (not the baseline): one B4 control row fails,
  `exc_default/c_O3_native_maxflags`, 0.987 → 0.998, CI upper 1.002. This is the same B4 variance. The baseline is
  not changed here; it moves when lever (a)+(b) are committed after verification.
How B3 reaches < 1.0× pool C (mandate: never open). Measured remaining parts (reports/native-2b.md):
- Two-version length check in `check()`: about 7%.
- Range-proved `d - 1` / sum overflow checks: about 7%.
- List header stored inside the record: about 10%.
All three together measured 1.5× pool C by hand. The rest is the data structure: a growable `List[Node]` against two
pointer fields.
Decided path: native-2b2 builds the three items above. Then B3 gets a language-level fixed-size form: VISION's
records with optional fields, or a fixed-length list type, through an EEP.
Switch rule: if native-2b2 is not ≤ 1.3× pool C, the fixed-size form is promoted ahead of native-2c.
B4: bounds-check removal for B4 (D-057, ~3.5%) moves to native-2b2 too, to make the -O2 win robust. claude-code-1's
prover-refusal and fuzz tests become due with it.
B1 (plan step 5, D-057 switch rule; reports/native-2b.md §2, 11 runs, identical bits):
- Plain SoA: 1.085× C -O2, slower. H-2a-SoA is refuted.
- Pair-split SoA: 1.012× at -O2, and **0.899× C -O2 / 0.914× C -O3 -march=native with AVX2**.
→ **B1 goes to the SIMD lever.** First form: a cgen pair-split transform plus runtime CPU dispatch (two compiled
copies, portable baseline fallback, identical bits checked against each other, a SCORECARD row proving the dispatched
path beats the fallback). This meets the owner's asm/SIMD rules without hand-written assembly.
Rule 2 (shared library): no. Arena layout and record sharing are code-generation details of Excession's C back end.
Dissent: gemini-hydrogen estimated 32-48 B/node would keep B3 well above pool C. Confirmed: 2.08×.

## D-060 2026-12-15 native-3 step 1: B1 goes to pair-split + `target_clones(x86-64-v3, default)` with an O3 clone (measured 0.84x C)
Status: decided. Owner order: faster than C now (native-3 brief).
Why: the only measured B1 win (0.90x, D-059) needed -march=native; this session showed a default -O2 binary reaches
0.84x when the pair pass is cloned for x86-64-v3 with O3, and refuted dispatch without the O3 clone (1.03x).
Decision:
1. **B1 lever = loop distribution + runtime dispatch.** cgen gets a generic transform: in a loop nest where the
   fields read by a pure prefix of the body (here x/y/z) are not written anywhere in the nest, the prefix is computed
   for all iterations first into stack arrays, then the rest runs in the original order (exact: same float ops in the
   same order per value). The pass for the prefix is emitted with
   `__attribute__((target_clones("arch=x86-64-v3","default"), optimize("O3")))` on gcc (clang: `target_clones` +
   `#pragma clang loop vectorize(enable)`; MSVC: fallback only). Evidence: `reports/native-3-b1.md`, a default -O2
   binary at **0.837x C -O2 / 0.838x C -O3 -march=native**, identical bits; dispatch without the O3 clone is 1.03x
   (refuted), so the O3 clone is part of the decision. ARM64: NEON is baseline, so the default clone already
   vectorises 2-wide; measure on the first ARM64 runner.
2. **Rejected as already done:** a CI decision rule for "faster" (claude-code-1): `tools/bench_vs_c.py` already
   claims a row only when the paired-bootstrap 95% CI upper bound is < 1 (D-055). LTO/`-fno-semantic-interposition`
   (gemini-hydrogen, accepted): 0% by construction, single TU with `static` functions. Plain SoA: refuted (D-059).
3. **B3:** gemini-hydrogen is right that O(1) whole-tree release (`xmark`/`xrelease`, cgen.py:138) and the size-class
   rejection already exist; D-059's switch rule (v8 = 1.5x > 1.3x) is triggered: B3 goes to the **language** lever,
   a frozen record's fixed-arity list field lowered to inline slots (16 B node), restricted form first.
4. **Order for native-3:** (a) B1 transform in cgen (this decision), (b) B2: hand ablation of the same O3-clone
   dispatch on `eval_a`/`mul_av` before cgen work, (c) B3 inline slots, (d) native-2c threads on B2 rows and B4,
   1-vs-N bit-identity over 20 repeats with a fixed chunk partition independent of N (claude-code-1's test 4).
5. **Tests required with the cgen build** (claude-code-1, accepted): output identity at -O0..-O3 incl. a check that no
   `-ffast-math`/`-Ofast` reaches gcc; fallback vs dispatched clone byte-identical (run with the clone forced off);
   negative test where a prefix field IS written in the nest (transform must not fire).
Switch rule: if the generated B1 row's 95% CI upper bound is not < 1.0 vs both C builds, drop `optimize("O3")` for
`-O3` on the whole TU at `exc -O2` and re-measure; if still not < 1, B1 moves to a hand asm kernel under the owner's
asm rules.
Rule 2 (shared library): no. A C-codegen transform specific to Excession's back end.
Dissent: none recorded this round; gemini-hydrogen preferred `target("avx2")` + `__builtin_cpu_supports`
(equivalent mechanism; `target_clones` chosen because it emits the resolver for us).

## D-061 2026-12-15 native-3a: D-060 loop split is in the compiler (exact, ~4% faster); B1 is NOT yet faster than C; next lever = record SoA inside split nests
Status: decided. Evidence: reports/native-3-b1.md "native-3a", bench/results/2026-12-15-native3a-vs-c.json.
Why: the generated split gives identical bits at every level and with the split forced off or forced to the portable
fallback. B1 `-O default` vs C -O2 moved from 1.020x (native-2b) to **0.961x, CI [0.921, 1.001]**. That is not a claim
(upper bound >= 1), and against C -O3 -march=native it is 1.047x (slower). D-060's success criterion failed.
Decision:
1. **Keep the transform** (cgen.py `split_plan`/`try_split`). Restricted form: a two-level `while` nest with checked
   bounds, a pure Float prefix (gather lets reading `L[I].f`/`L[J].f`, then compute lets with `/` or `math.sqrt`), and
   no calls except math.*/length, no return, nothing assigned that the prefix reads. The whole nest is one `XHOT`
   function: `target_clones("arch=x86-64-v3","default")` + `optimize("O3","no-math-errno","fp-contract=off")`.
   Measured: making pass B hot alone gives 0%; all three passes must be hot. It is on only where measured (gcc >= 11,
   x86-64 Linux, optimized); everywhere else the original loop runs, so other platforms have no regression.
2. Exact simplifications inside split nests: pass C reuses pass A's bounds checks (same index sequence, L unchanged);
   `L[I]` is checked once per outer iteration, only when the inner loop runs; `+1` after a passing `<` check is
   unchecked; failures in pass B are int64 OR flags checked after the loop (a `?:` minimum is not vectorised by gcc).
   Buffers are function-local statics (a 32 KiB stack frame was stack-probed on every call: 1.2x).
3. **Amends D-060's switch rule.** The first step (whole-TU O3) is already measured by `-O max`: 1.067x vs C
   -O3 -march=native, so it fails. Before the asm kernel, B1's next lever is **struct-of-arrays storage for
   List[record of scalars] read inside a split nest**. Evidence: hand C with SoA, run-time n and all passes hot gives
   0.92x (one informal batch). The ablated generated function without bounds checks and flags gives 0.24 s (~0.92x).
   Assembly cannot remove a layout cost, so asm comes after SoA.
4. B2/B3/threads order from D-060 §4 stands (b: B2 hand ablation, c: B3 inline slots, d: native-2c).
Switch rule: if the SoA-in-split generated row's CI upper bound is not < 1 vs C -O2 on a quiet machine, B1 goes to the
hand asm kernel under the owner's asm rules. Re-measure all native-3a rows with no third-party load before any claim.
The speed gate failed on B4 (machine code unchanged, noise under load). Merge waits for a clean gate re-run or Murat.
Rule 2 (shared library): no. Code-generation specific to Excession's C back end.
Dissent: claude-code-1's order (B3 and threads first) would have avoided spending this session on a row that is still
unclaimed. It is recorded, and it is not adopted, because the B1 lever is now 4% from the line with a measured path.

## D-062 2026-12-24 native-3b: B2 goes FIRST, with exact row-blocked vectorization (hand test 0.28-0.33x C -O2, identical bits)
Status: decided. Evidence: bench/c/b2_spectral_rows.c (hand C, same per-row operation order as bench/c/b2_spectral.c),
one informal interleaved batch of 7 runs, n=2000, quiet machine (load 0.7), gcc 13.3.0, Ryzen 3 5425U. Medians:
C -O2 0.183 s; C -O3 -march=native 0.180 s; rows W=4 explicit lanes in a `target_clones("arch=x86-64-v3","default")`
-O2 build 0.051 s (0.28x); rows W=4 generic-lane form 0.061 s (0.33x); rows W=2 plain -O2 SSE2 0.126 s (0.69x);
rows W=4 at plain -O2 with no AVX2 clone 0.748 s (4.1x SLOWER: emulated 256-bit vectors); W=8 0.386 s (2.1x slower).
Output `%.17g` is bit-identical to C -O2 at n=2000 and n=1003 (odd n hits the scalar remainder). C -O3 -march=native differs
in the last digit (FMA contraction), as the existing bench note says.
Why: exact, because each SIMD lane is one row i and does that row's scalar ops in the same j order. Nothing is reassociated,
-ffp-contract=off, and IEEE division is correctly rounded in every lane. This is haiku's "vectorize across i". gemini's
"batch 4 j with a serial add" keeps a 4-cycle add chain per j, so it is not adopted as the first form.
Decision:
1. Order for native-3b: (a) B2 row-blocking in cgen, (b) B1 SoA-in-split (D-061), (c) examples to >= 10 with
   interpreter + native -O0/-O2/-O3 tests, (d) version 0.2.0 + README "What Excession can do", (e) B3 inline slots
   only after (a)-(d). sonnet's "examples/version before levers" is partly adopted: (c)/(d) do not wait on (b) failing.
2. cgen form (restricted): a reduction `while` nest whose inner body is pure Float on (outer index, inner index, read-only
   list element), with one accumulator per outer iteration and one store per outer iteration. Emit W=4 lanes in the AVX2
   clone and W=2 in the default clone, with a scalar remainder. The plain W=4 form must never reach a non-AVX2 build
   (measured 4.1x slower).
3. Fairness: report row-blocked hand C (this file, built -O2 with the same clones) as a separate "hand-optimized C"
   control row. The claim stays against the idiomatic C in bench/c/ (owner rule). No restrict, PGO or fast-math in claims.
   Add a `c_O3_native_restrict` control for B1/B2 (haiku). Before release notes, every claimed row is re-measured in a
   fresh `--runs 7` session that was not used for picking the variant (sonnet, against selection bias).
4. B3: the "faster than C" wording stays scoped to malloc C (SCORECARD line ~226 already says "not the best C"). The
   release notes must also show the pool-control rows (1.7-2.1x slower).
5. PGO: not in -O max. At most an explicit `--pgo` later, with a matching C `-fprofile-use` row (gemini, sonnet).
Switch rule: if the generated B2 row is not CI upper < 1 vs C -O2 at default AND vs C -O3 -march=native at -O max, ship
the hand-C finding in the report only and move to (b).
Rule 2 (shared library): no. Row-blocking is code generation for Excession's C back end. The ablation timer is a
throwaway script.
Dissent: gemini preferred j-batching. It is not measured; a hand test of it can be added in the same file if anyone wants.

## D-063 2026-12-25 native-3b build: B2 row blocking is in the compiler (B2 0.32x C, exact); 13 tested examples; version 0.2.0
Status: decided. Evidence: SCORECARD §6b native-3b rows; bench/results/2026-12-25-native3b-confirm-vs-c.json (fresh
confirm run) and bench/results/2026-12-25-native3b-vs-c.json (selection run); reports/native-3b-research.md;
tests/test_native3.py `RowBlockTests`; tests/test_examples.py.
Why: the D-062 restricted form, generated by cgen (`rows_plan`/`try_rows`), measured B2 `-O default` at 0.315x C -O2
[0.313, 0.318] and `-O max` at 0.319x C -O3 -march=native [0.317, 0.320]. That meets D-062's switch-rule target at both
levels. Output is bit-identical to bench/c/b2_spectral.c at -O2 (n=1003 test). The bootstrap path matches at every
level, with rows off, and with the W=2 kernel forced.
Decision:
1. **Keep row blocking.** Kernels: W=4 in a `target("arch=x86-64-v3")` kernel chosen by `__builtin_cpu_supports`
   (or always, when built with AVX2), W=2 otherwise. `-DXNO_ROWS` turns it off. The original loop always follows and
   runs the remainder rows. If the CPU check fails, a divisor is zero, a read is out of bounds, or the output list
   is a read list, the original loop takes over, with the same errors at the same place.
2. **Claim rule for this release:** a row is claimed only when the CI upper bound is < 1 in both the selection run
   and the fresh confirm run (sonnet's selection-bias point). Claimed: B2 at both levels against both C builds, B1
   `-O max` vs C -O2, B3 vs malloc C (the pool rows are shown next to it), B4 `-O max`. NOT claimed: B1 `-O default`,
   B4 `-O default` (the selection runs reached 1.141 and 1.016).
3. **Controls answer the fairness questions.** C with `restrict` runs at the same speed as plain C (0.318x vs
   0.319x), so "no aliasing" alone is not what gcc lacks: it lacks the cross-row transform. Hand row-blocked C is
   about equal (Excession 0.95x of it), so the honest wording is "faster than idiomatic C, equal to
   hand-vectorized C". Fast-math C is still 1.25x faster (was 4.07x).
4. **Examples:** 13 programs in examples/ (7 new), each with a first-line comment, `.expected.txt` and a README row.
   tests/test_examples.py runs every one on the bootstrap path and through `exc FILE.exc`. It also compiles every
   native-capable example (at least 8) at -O0/-O2/-O3 and requires byte-identical output and the same exit code.
   Native runs skip without a C compiler.
5. **Version 0.2.0** (native back end + gcc flags + native-2/3 speed work since 0.1.1). CHANGELOG and the README
   "What Excession can do" section use SCORECARD rows only. Push, tag and release wait for Claude Code's review
   (owner order).
6. **Not done this session, order unchanged:** B1 SoA-in-split (D-061), the `_Thread_local` split buffers before
   native-2c, B3 inline slots, threads. gemini's j-batching hand test was not run; row blocking already met the
   target, so it is dropped unless row blocking regresses.
7. Fix found in review: the CPU-check helper is `__attribute__((unused))`. Without it, programs without a row nest
   failed `-Wall -Werror` (tests/test_native2.py caught it).
Switch rule: if a later quiet-machine run shows any claimed B2 row with CI upper >= 1, or any output difference from
the bootstrap path, row blocking is turned off by default (`XNO_ROWS`) until fixed. If a re-run of B1/B4 `-O default`
passes the both-runs rule, those rows are claimed then.
Rule 2 (shared library): no. Row blocking and the example runner are specific to Excession's back end and tests.
The paired-bootstrap CI already lives in excession/benchstats.py (stdlib, D-055) and is unchanged.
Dissent: haiku wanted the B3 malloc claim withdrawn. It is kept, scoped, with the pool rows beside it (D-062 §4).

## R-0.1.1 2026-12-14 accept-0.1.1 release decision (written as D-055 on main in parallel with native-1's D-055; relabelled R-0.1.1 at the 2026-12-25 merge so D-055 stays unique): FIX, then release the fixed SHA
Release status: decided (leader [opus]).
Decision: 51e71c7 is not tagged. rename-4 left the release pipeline half-renamed: PyInstaller builds `dist/exc` but
release.yml used `dist/excession(.exe)`, passed `--package exc` (rejected by packaging.py), and checked `_excession`
in the rpm; packaging.py installed `/usr/bin/excession` and `_excession` while release.yml/tests expect `exc`/`_exc`.
Fixed: the shipped binary/command is `exc`/`exc.exe` everywhere (release.yml, packaging.py, wxs, scoop, winget,
chocolatey, homebrew, build-pkg.sh); install dir and package names stay `excession`. Docs: the CHANGELOG 0.1.1 entry
uses exc/excession and no longer claims a PyPI/Snap publish; README/INSTALL use `cd excession` and `exc FILE.exc`;
SCORECARD no longer says "No measurements exist yet"; D-050 carries the literal "Approved by Murat".
Why: a tag on 51e71c7 would fail every native release job (D2/D4/D8). Release = the commit holding these fixes,
once CI on that exact SHA is green on Linux/macOS/Windows and a release.yml workflow_dispatch dry run builds all assets.
Switch rule: if that CI run fails, the failing job's fix goes in the same branch and this decision applies to the new SHA.
Dissent: none on FIX. claude-code-1 asked for an asset-content name scan in release.yml; done by hand for the wheel
this round (only the allowed README history line in METADATA), the CI step is queued for 0.1.2, not blocking.


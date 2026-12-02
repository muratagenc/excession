# Excession scorecard (Step 0, 2026-12-02)

**No measurements exist yet.** Every number below is a *target*, not a result. A claim about speed or
friendliness may only quote a row of the results table (§6) together with its date, machine and versions (D-014).

## 1. Run-time benchmarks

| id | task | source of reference programs | why |
|---|---|---|---|
| B1 | n-body | Computer Language Benchmarks Game (CLBG) | float loops |
| B2 | spectral-norm | CLBG | numeric kernels |
| B3 | binary-trees | CLBG | allocation, memory model |
| B4 | fannkuch-redux | CLBG | integer and array work |
| L1 | money ledger: parse 10⁶ transactions, sum, split | ours | Excession's money claim (0.2+) |
| L2 | interop boundary: 10⁶ calls to Python `math.sqrt` with `Any` checks | ours | cost of the dial and interop |
| L3 | compile latency: cold, and after a 1-line edit in a 5 000-line program | ours | build speed (VISION 7) |
| L4 | deep drop: free a 10⁷-node list; report p99.9 pause | ours | "no GC pauses" (0.3+, decides D-010) |

Languages: Excession, Python (CPython 3.12), C (gcc -O2), Rust (release), Go, Julia. **Two baselines for each language
in CLBG tasks:** the fastest CLBG entry, and an *idiomatic* entry (no SIMD intrinsics, no unsafe, ≤ 1.5× the
Python LOC). Excession is compared mainly against the idiomatic entry. Idiomatic entries are written by us and
reviewed by a member who did not write them.

**Protocol** (Kalibera & Jones, ISMM 2013, doi:10.1145/2464157.2464160): pin the versions and inputs, record the
machine (CPU, governor, kernel), use warm-up plus ≥ 10 timed runs per process and ≥ 3 processes, and report the
median and a bootstrap 95% CI. **Report the ratio for each task before any geometric mean.** A single task more
than 2× worse than the previous release blocks the release, whatever the mean says. Each runtime check (Int
overflow, `Any` checks, unit checks) has its own switch, so its cost can be reported separately.

Metrics per task: wall time, peak RSS (`/usr/bin/time -v`), compile time, non-blank non-comment LOC.

## 2. Friendliness: 10 seeded beginner errors

Each record is checked automatically (from 0.1). `fix_compiles` means: apply `fix_diff` and the program compiles
and runs to the expected output. `vocab_ok` means the message contains no word from a higher dial level's list
(SPEC §7).

```seeded
id: S-01  source: if x > 3:  /  print x            expected_code: E003  must_mention: colon  fix_diff: drop ':'
id: S-02  source: total = 5 (no let/var)           expected_code: E012  must_mention: var,let  fix_diff: 'var total = 5'
id: S-03  source: if items (List)                  expected_code: E020  must_mention: is_empty  fix_diff: 'if not items.is_empty()'
id: S-04  source: print "a" + 3                    expected_code: E021  must_mention: text,number  fix_diff: '"a{3}"'
id: S-05  source: tab-indented block               expected_code: E002  must_mention: spaces  fix_diff: tab -> 4 spaces
id: S-06  source: let x = 1 / x = 2                expected_code: E011  must_mention: let,var  fix_diff: 'var x = 1'
id: S-07  source: names[3] on a 3-item list        expected_code: E050  must_mention: 3 items,0..2  fix_diff: 'names[2]'
id: S-08  source: print -x                         expected_code: E013  must_mention: print(-x)  fix_diff: 'print(-x)'
id: S-09  source: 10 mod 0 / 10 / 0                expected_code: E031  must_mention: zero  fix_diff: guard 'if d != 0'
id: S-10  source: fn f(a) called as f(1, 2)        expected_code: E015  must_mention: 1,2  fix_diff: drop extra argument
```
0.2 adds: S-11 `$5 + 3 shares` (E040), S-12 `$1.00 / 3` (E042), S-13 USD + EUR (E041).

**Clarity rubric.** (a) the automatic checks above: correct code, `must_mention`, `fix_compiles`, `vocab_ok`,
location shown. (b) Human coding of edits after an error, following Marceau, Fisler & Krishnamurthi (SIGCSE
2011, doi:10.1145/1953163.1953308). The exact category set must be copied from the paper before it is first used
(owner: claude-code-2). We have not verified it yet.

**Evidence status.** The literature on better error messages is mixed (Denny et al. ITiCSE 2014,
doi:10.1145/2591708.2591748: "appears ineffectual"; Becker et al. ITiCSE-WGR 2019, doi:10.1145/3344429.3372508:
mixed). "Friendlier than Elm/Rust" is therefore a **hypothesis**. The same seeded errors are written in Elm,
Rust and Python, and their real compiler messages are scored with rubric (a).

## 3. Human time-to-fix study: NOT measurable in 0.x

We have no participants. Planning numbers: assume novice time-to-fix has CV ≈ 0.5 (an assumption, not measured),
compare on the log scale, d = 0.5, α = 0.05 two-sided, power 0.8. Then n ≈ 2(1.96+0.84)²/0.5² ≈ 63 per group for
independent groups, and n ≈ 63(1−ρ) for a within-subject design, where ρ is the within-person correlation
(unknown). The design must counterbalance language order, report medians with bootstrap CIs, and model clustering
by participant and by error. **LLM proxy** (allowed now): a fixed local model (`sharedlib.ollama`) fixes each
seeded error from the message alone. We record its fix rate. It is always labelled "LLM proxy, not human data".

## 4. Targets per release (targets, not results)

| release | run time | friendliness | build |
|---|---|---|---|
| 0.1 (→Python) | report the ratio vs CPython on B1–B4 with all checks on; budget ≤ 1.5× geomean and no task > 3×; no speed claim | 10/10 seeded errors pass code + must_mention + fix_compiles + vocab_ok; source-mapped tracebacks 100% | L3 cold compile ≤ 200 ms for 1 000 lines |
| 0.2 | same budget; L1 within 1.2× of Python `decimal` | S-11..S-13 pass; LLM-proxy fix rate ≥ the Python messages' rate on the same errors | — |
| 0.3 (typed→C) | typed subset: B1–B4 ≤ 2× idiomatic C (aspirational) | — | L3 incremental ≤ 100 ms |

## 5. What we cannot measure yet

Human time-to-fix; learnability over weeks; "fastest" against JIT/AOT tiers that do not exist; GC pauses (no
level 2); portability (wasm/GPU); the quality of the AI assistant.

## 6. Results

| date | release | task | metric | value | CI | machine | versions |
|---|---|---|---|---|---|---|---|
| — | — | — | — | none yet | — | — | — |

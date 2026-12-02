DECISION ROUND (Murat's order — read the "Decision mandate" in .debating.md first).

Murat: "force the team to make a decision, no rejection, outcome is the most important goal".

Decide these four, now, each with Status: decided. Then the leader updates decisions.md, SPEC.md and SCORECARD.md.
Nothing may remain marked OPEN, pending or needs-Murat anywhere in the docs.

1. D-002 English-like code. VISION item 2 wants `buy 3 shares of SPY if price < average(200 days)` to read like
   that. Do not reject it. Decide the exact design that allows English-like word order without ambiguity
   (e.g. a fixed set of grammar forms such as trailing `if` / `unless`, `of`, unit phrases, still one canonical form
   that `exc fmt` produces). Give the grammar rule and 3 examples with expected output/errors.
2. D-010 memory model for the "owned" level. Pick one now (default + the L4 measurement and threshold that would
   make us switch, and to what).
3. D-015 the "traps". Multiple dispatch (Julia) and declarative queries/rules (SQL/Prolog) are VISION goals: decide
   HOW and WHEN each enters (restricted form, release number, library vs syntax), with the constraints that keep
   errors local and compilation fast. Keep the other bans only if they don't remove a VISION goal.
4. D-017 dependencies. Decided by Murat's lead (record it): Excession is a PUBLIC product, so anyone who clones the
   GitHub repo must be able to run it with only Python 3.10+. The toolchain uses the standard library only; no
   sharedlib, claude_cli or pip packages. Remove the sharedlib imports the scaffold put in excession/__main__.py.
   House rule 2 still applies the other way: generic algorithms we write here (e.g. money split, benchmark stats)
   get COPIED into ~/swhouse/libs/sharedlib for our other projects; Excession never imports it.

5. HARDWARE (Murat's order: "it has to be so advanced, must check the hw of the pc they're installing, and take
   advantage of all available hw resources, including gpu, tpu etc"). Decide the full strategy as D-019:
   - a hardware profile: CPU architecture and cores, SIMD (SSE/AVX2/AVX-512/NEON/SVE), RAM, GPUs (NVIDIA CUDA,
     AMD ROCm, Apple Metal, Intel), NPUs/TPUs (Google TPU, Apple Neural Engine, Intel/Qualcomm NPUs); detected at
     install time and by `exc hw`, stored per user, refreshed when hardware changes;
   - how programs use it WITHOUT the programmer writing device code: which constructs run in parallel on all CPU
     cores (pure functions — the effect system makes this safe), which go to GPU/TPU (array/tensor operations),
     with automatic CPU fallback and identical results (the golden tests must pass on every device);
   - the release for each piece. 0.1 compiles to Python, so it can only detect and report, and use multiple CPU
     cores where safe; GPU/TPU execution needs the compiled backend (0.3+, e.g. via MLIR/LLVM targeting CUDA, ROCm,
     Metal and XLA for TPUs). Decide the release numbers, and the scorecard measurements (speed-up per device) that
     must exist before any "uses your GPU" claim is made public.

6. QUANTUM (Murat's order: "should use lessons learned from quantum computing, and should be compatible with
   quantum computer programming"; VISION item 12). Decide as D-020: which quantum-PL ideas Excession adopts and
   where (e.g. linear/affine values ~ the "owned" level, uncomputation, measurement as an effect), how quantum code
   is written (a `quantum` effect / qubit type / library), the compatibility path (OpenQASM 3 and/or QIR output,
   simulators, cloud QPUs via Python interop first), and the release for each. A research report on quantum
   programming will follow; decide now with the best default and switch rules.

7. HUMAN LANGUAGE AND IMPLANTS (Murat's order: "we must also study human languages and make Excession a better
   interface between computers and humans, since it could be used in invasive AI chip implants in the future";
   VISION item 13). Decide as D-021: which human-language/cognition lessons shape the syntax and errors now
   (and how they're measured), multilingual keywords or not, and the safety-critical profile for implant-class
   software (what subset, which guarantees: memory safety, bounded time/memory, no GC pauses, contracts, effects
   that track data leaving the device), with releases. A research report follows; decide now with the best
   default and switch rules.

8. CONCURRENCY AND PARALLELISM (Murat: "don't forget things like multithreading, parallel processing etc";
   VISION item 14). Decide as D-022 the concurrency model: threads vs tasks vs actors/processes (or a layered
   mix), async I/O style (async/await vs green threads/fibers as in Go/Erlang/Java virtual threads), structured
   concurrency, how data races are prevented (ownership, immutability, effects), parallel loops/maps and reductions
   over CPU cores (work-stealing), SIMD, supervision/fault tolerance, distributed processes, and how this connects to
   GPU/TPU offload. Also: what 0.1 (Python-hosted, GIL/free-threading limits) can honestly offer now, and the
   release for the rest.

Also: sweep decisions.md and SPEC.md for any other OPEN/pending item and decide it the same way.
Keep tests passing: python3 -m unittest discover -s tests -t .

FEATURES.md lists 123 features from 70 years of languages, including quantum computing (Murat: "we need a wider list gathered from other
old languages"); the plan-1 session places every row. Here, keep the 8 decisions consistent with it.

RESEARCH IS IN: read reports/Designing a new language from scratch.md (and the notes in
research_notes/Designing a new language from scratch/) before deciding. Use its evidence; the full plan review is
the next session (plan-1), so here decide the 7 items above and leave the roadmap to plan-1.

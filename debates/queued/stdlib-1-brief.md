# stdlib-1 brief (2026-12-14) — gencai standard library (Murat A. Genc, owner decision, fixed)

Owner order: "it has to have a standard library, STL". Today the plan has only scattered pieces (P2-2 money/ledger,
P2-9 JSON/CSV, P5-1 arrays, P6 quantum). Design ONE coherent standard library. Also fixed: "faster than C"
(speed-c-1) — the containers/algorithms are where much of that speed is won or lost.

Decide, with sources (C++ STL/ranges, Rust std, Python stdlib, Go std, Swift, Julia Base):
1. Scope and module tree (std.collections, std.algo, std.text, std.math, std.io/fs/path, std.time/date, std.json/csv,
   std.money/units/ledger, std.random, std.concurrency/par, std.net/http, std.test, std.array/tensor + autodiff (for building AI software; NO LLM calls), std.quantum...):
   what is in Core 1.0, what is later, what stays a package.
2. STL-style core: generic containers (List, Map, Set, Deque, PriorityQueue, sorted maps), iterators/ranges and lazy
   pipelines, algorithms (sort, search, partition, reduce...), with complexity guarantees documented per call and
   zero-cost generics after the 0.3 back end (monomorphization), value semantics, effects on every API.
3. Language features it needs first (generics P2-9, traits P4-9, modules) and the order: which modules ship in 0.2
   (on the Python host) and how they move to native in 0.3 without API changes.
4. Rules: friendly names, one obvious way, every API documented with an example that runs as a golden test,
   errors from the E-catalog, stdlib written in gencai itself where the compiler allows (dogfooding), no Python
   leak in public APIs.
5. ROADMAP changes (tasks, Fibonacci points, gates, switch rules) and SCORECARD rows (e.g. sort/map benchmarks vs C++ STL).
Output: debates/stdlib-1-decision.md + STDLIB.md (design) + ROADMAP/SCORECARD edits (docs only, no code this step).
Queue placement: the team decides (default: after speed-c-1, before hw-live-1).

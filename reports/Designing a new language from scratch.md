# Build Excession by Restricting One Core

Seventy years of language history give one answer to Murat's question. A new language that wants to be friendlier than Python, as fast as C, safe, AI-native, heterogeneous, quantum-ready and fit for implants succeeds only if all of those goals are delivered as **restrictions and profiles of one small, well-specified core**. Bolting them on as separate features is what killed PL/I, ALGOL 68 and Perl 6. Every language that lasted had a vehicle that carried it to users: Fortran had the IBM 704, C had Unix, JavaScript had the browser and Python had C libraries and then NumPy. Every language that stalled since 2000 stalled on process: overclaiming, closed compilers, rewrites, ecosystem splits or 7–19 years to a stable release. Syntax was rarely the cause. For Excession this means keeping the Python-hosted compiler and Python output as the vehicle and adding a C back end for speed. GPUs, TPUs and quantum hardware are reached by emitting standard text formats (StableHLO, OpenQASM 3, QIR) to existing compilers, and the implant goal is met through a "certified" profile that emits checkable C. The effect system is the keystone, because it is what makes automatic parallelism, accelerator offload, quantum measurement rules, AI-call logging and neural-data egress control decidable rather than magic. The evidence also sets hard limits on honest claims. Fully automatic parallelization has failed for 30 years. Bit-identical floating point across CPU, GPU and TPU is not achievable in general. Studies of better error messages show mixed effects. No implanted BCI has FDA marketing approval as of December 2026. The plan at the end of this report therefore turns every vision goal into a dated deliverable with an acceptance test, and attaches to every decision the measurement that would change it.

## Seventy years of languages reward a vehicle, a small core and stable promises

### Survivors rode a vehicle; elegant orphans exported ideas

The first lesson from the 1950s is that performance credibility opens the door. Backus wrote in 1978 that "had we failed to produce efficient programs, the widespread use of languages like FORTRAN would have been seriously delayed" ([Backus 1978](https://www.softwarepreservation.org/projects/FORTRAN/paper/p165-backus.pdf)). C's success, in Ritchie's own words, came first from "the success of Unix itself", and second from being "a simple and small language, translatable with simple and small compilers" ([Ritchie 1993](https://www.bell-labs.com/usr/dmr/www/chist.html)). Distribution channels mattered more than design quality. COBOL spread because the Department of Defense "promptly pressured computer manufacturers to provide it" ([Wikipedia: COBOL](https://en.wikipedia.org/wiki/COBOL)). BASIC spread because its compiler was free and it fit the newest cheap hardware ([Wikipedia: BASIC](https://en.wikipedia.org/wiki/BASIC)). Pascal travelled on a portable p-code kit ([Wikipedia: Pascal](https://en.wikipedia.org/wiki/Pascal_(programming_language))). The technically admired languages of that era survived mostly as idea donors. ALGOL 60 was hindered by "the absence of standard input/output facilities" ([Wikipedia: ALGOL 60](https://en.wikipedia.org/wiki/ALGOL_60)). Simula's compiler distribution was "greatly hampered by the high prices asked", set on the official belief that languages "only had a 3-5 years lifetime" ([Dahl 2001](https://www.mn.uio.no/ifi/english/about/ole-johan-dahl/bibliography/the-birth-of-object-orientation-the-simula-languages.pdf)). Smalltalk-80 shipped under a restrictive license ([Wikipedia: Smalltalk](https://en.wikipedia.org/wiki/Smalltalk)). Yet garbage collection, closures, type inference, algebraic data types, classes and live environments were all invented between 1958 and 1978. Their return to the mainstream took 20–40 years because implementations, hardware and distribution lagged, not because the ideas were wrong.

The 1980s and 1990s repeated the pattern at larger scale. Every language near the top of today's rankings had a platform monopoly or an ecosystem bridge. Python sits at **20.86% on TIOBE in November 2026, nearly double C** ([TIOBE](https://www.tiobe.com/tiobe-index/)). It got there through readable syntax plus a C extension interface on which NumPy and then the ML stack were built. Languages tied to a single vendor shrank when the vendor changed course: Objective-C, VB6, Delphi and MATLAB. Lua's authors dropped their academic-only license because "Perl and Tcl were free" ([Lua history](https://www.lua.org/history.html)). Erlang was banned for new products by its own sponsor in February 1998 and survived because it was open-sourced that December ([Erlang Solutions](https://www.erlang-solutions.com/blog/twenty-years-of-open-source-erlang/)). Eiffel's contracts, Haskell's type classes and Erlang's supervision trees spread everywhere except through their original languages.

The 2000s and 2010s sharpened the lesson into a rule: **offer something the host ecosystem cannot absorb, at near-zero migration cost**. TypeScript added a checker that JavaScript itself could not add. It became **GitHub's #1 language by monthly contributors in August 2025** ([GitHub Octoverse 2025](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/)). CoffeeScript offered only syntax, and ES2015 absorbed it ([Wikipedia: CoffeeScript](https://en.wikipedia.org/wiki/CoffeeScript)). Hack lost its migration path the moment HHVM dropped PHP support ([HHVM blog](https://hhvm.com/blog/2018/09/12/end-of-php-support-future-of-hack.html)). Elixir took a 25-year-old VM, added ergonomics and tooling, and later added types through inference and warnings with no new syntax ([Elixir v1.19](https://elixir-lang.org/blog/2025/10/16/elixir-v1-19-0-released/)). Dart 1 needed other browser vendors to ship its VM, and none did ([Dart news 2015](https://news.dartlang.org/2015/03/dart-for-entire-web.html)). D split its community twice at once, over the standard library (Phobos vs Tango) and over the language version (D1 vs D2). A community member called the split a source of "a lot of bitterness and resentment" ([D forum](https://forum.dlang.org/post/pts3d2$ir5$1@digitalmars.com)). Scala 2.13 still ran **55.2% of commercial projects against 29.3% on Scala 3** four years after Scala 3 shipped ([VirtusLab 2025](https://lp.virtuslab.com/wp-content/uploads/2025/02/Scala-Projects-Maintenance-Report.pdf)).

### Size, frozen accidents and big-bang successors killed the rest

The failures name their own causes. Hoare sat on the PL/I committee and watched a description that "had already undergone some seven thousand corrections". He drew the rule Excession most needs: **"A feature which is included before it is fully understood can never be removed later"**, and "the price of reliability is the pursuit of the utmost simplicity" ([Hoare 1980/81](https://www.cs.princeton.edu/courses/archive/spr10/cos333/hoare.turing.pdf)). Early accidents became permanent. An interpreter written by surprise "tended to freeze the form" of Lisp ([McCarthy 1979](http://www-formal.stanford.edu/jmc/history/lisp/lisp.html)). C's missing argument types needed what Ritchie called the "boldest and most painful innovation" to repair ([Ritchie 1993](https://www.bell-labs.com/usr/dmr/www/chist.html)). Prolog promised that users could ignore the inference engine, then forced them to steer it with cuts ([Wirth 2005](https://people.inf.ethz.ch/wirth/Articles/GoodIdeas_origFig.pdf)). Safety was wanted early too. Hoare's ALGOL customers in the 1960s "unanimously" refused an option to switch off subscript checks because they knew how often such errors occur in production ([Hoare 1980/81](https://www.cs.princeton.edu/courses/archive/spr10/cos333/hoare.turing.pdf)).

Breaking transitions without mechanical migration cost about a decade each. Python 3.0 shipped in December 2008, but Python 2 lived until 1 January 2020 ([python.org](https://www.python.org/doc/sunset-python-2/)). Dropbox's migration "took three years, and … is still in progress" in late 2019 ([Stack Overflow Blog](https://stackoverflow.blog/2019/11/14/why-is-the-migration-to-python-3-taking-so-long/)). Perl 6 was announced in 2000 and renamed Raku in 2019 ([LWN](https://lwn.net/Articles/802329)). The cure was time-based trains plus incremental change. C++ moved to a three-year train after a 13-year gap between C++98 and C++11 ([Stroustrup HOPL-IV](https://www.stroustrup.com/hopl20main-p5-p-bfc9cd4--final.pdf)). Java moved to a six-month cadence ([Reinhold 2017](https://mreinhold.org/blog/forward-faster)). JavaScript abandoned ES4 and shipped ES5 and then yearly editions ([Wikipedia: ECMAScript versions](https://en.wikipedia.org/wiki/ECMAScript_version_history)).

### Recent launches failed on process, not syntax

The 2016–2026 cohort shows that small teams can win if they are funded, focused and visible. Gleam has no corporate backer and ships its compiler, LSP, formatter and package manager in one binary. It entered the 2025 Stack Overflow survey as **the second most-admired language at 70%, behind Rust's 72%** ([SO 2025](https://survey.stackoverflow.co/2025/technology/)). Pike's Go retrospective credits gofmt, the go command, fast builds, a written spec and the Go 1 compatibility promise more than any language feature ([Pike 2024](https://commandcenter.blogspot.com/2024/01/what-we-got-right-what-we-got-wrong.html)). The stalls are all about process. Elm went **about 6.7 years without a compiler release** after October 2019 ([elm/compiler releases](https://github.com/elm/compiler/releases)). Roc rewrote its compiler from Rust to Zig and shipped its first numbered release only on 30 November 2026 ([roc releases](https://github.com/roc-lang/roc/releases)). Carbon has had nightlies only since 2022, with 0.1 at "the end of 2026 at the earliest" ([Carbon roadmap](https://docs.carbon-lang.dev/docs/project/roadmap.html)). Mojo kept its compiler closed from 2023 until 18 August 2026, a week after 1.0 ([Simon Willison](https://simonwillison.net/2026/Aug/18/mojo-is-now-open-source/)). Lattner is quoted as saying "we oversold Mojo as a Python superset too early" ([HN quote](https://hn.svelte.dev/item/44331316)). Vale and Austral, the one-person projects with no funding or production user, have not released in more than three years.

### Eight failure causes map directly onto Excession's vision

The case catalogue reduces to eight causes. Every one of them threatens a specific Excession goal, and each has a cheap countermeasure if it is adopted early.

| Cause | Historical cases | The Excession goal it threatens | Countermeasure in this plan |
|---|---|---|---|
| Claims ahead of code | V's "zero dependencies", no-leak and compile-speed claims failed on release ([Xe Iaso](https://xeiaso.net/blog/v-vaporware-2019-06-23/)); Itanium's "wished-for compilers" ([USENIX 2005](https://www.usenix.org/legacy/event/usenix05/tech/general/gray/gray_html/index.html)) | "fastest", "friendliest" | A claims test: no superlative without a scorecard row |
| "Best for everything" scope | PL/I, ALGOL 68, Perl 6, Red ("chasing different objectives" ([Red 2022](https://www.red-lang.org/2022/07/the-road-to-10.html))), Julia's founding wish list | all 14 VISION goals at once | One core plus subtractive profiles; feature-admission rule |
| Compiler magic for parallelism | HPF "could not always match" MPI ([CACM 2011](https://cacm.acm.org/research/the-rise-and-fall-of-high-performance-fortran)); Fortress type system vs VM ([Computerworld](https://www.computerworld.com/article/1421909/oracle-winding-down-open-source-hpc-language-project-started-under-sun.html)) | "uses all the hardware" automatically | Stated parallelism over pure code, explained placement |
| No killer use case | Ceylon, Dart 1, Eve (30+ versions, then wound down ([Granger 2016](https://chris-granger.com/2016/07/21/two-years-of-eve/))) | "general-purpose" | Beachhead: money-correct automation and data scripts |
| No interop | Swift for TensorFlow (archived Feb 2021 ([tensorflow/swift](https://github.com/tensorflow/swift))), Dart 1 | "friendlier than Python" | Python output and two-way Python interop |
| Ecosystem breaks | Python 2→3, Scala 2→3, D, Hack | long-term evolution | Editions from 0.4, `exc fix` migrations |
| Closed process | Elm, Jai, early Mojo, Midori ([Duffy 2015](http://joeduffyblog.com/2015/11/03/blogging-about-midori/)) | AI-built credibility | Public debates, decisions and tests from day one |
| Hidden correctness debt | Julia: no formal interfaces, silent wrong answers ([Vishnevsky](https://yuri.is/not-julia/)); time-to-first-plot latency until 1.9 ([Julia 1.9](https://julialang.org/blog/2023/04/julia-1.9-highlights/)) | multiple dispatch, speed | Static overloading with coherence; AOT plus caches |

Murat's VISION is greedier than Julia's 2012 wish list. It is that list plus quantum hardware, implants and AI. Under Murat's rules, cutting goals is not allowed, so the historical record leaves one viable shape. Every hard goal becomes a **restriction** of one core rather than an addition to it: a kernel subset for GPUs, a kernel subset for qubits, a certified subset for implants, and a level dial for learners. Ada/SPARK and Rust's `no_std` show this works. One language serves avionics and general systems because its profiles *remove* features. PL/I, which *unioned* them, could not do that.

## A Python-hosted front end that emits text to proven back ends

### The front end must be lossless and query-based before features pile up

Industrial compilers that need IDE support use hand-written parsers that produce a **lossless syntax tree**. In Roslyn's red–green design, an immutable "green" tree stores widths and is reused across edits, while a thin "red" facade is rebuilt on demand ([Lippert 2012](https://ericlippert.com/2012/06/08/red-green-trees/)). rust-analyzer copies this design and keeps the syntax layer independent of semantics ([rust-analyzer guide](https://rust-analyzer.github.io/book/contributing/guide.html)). The semantic layer should be memoized queries keyed by stable item identities, with positions kept out of results. rust-analyzer's team says most of the work in making incrementality durable is "introducing effective early cutoff shields and preventing volatile details like positions from accidentally sneaking in" ([rust-analyzer blog](https://rust-analyzer.github.io/blog/2023/07/24/durable-incrementality.html)). The formatter, LSP, `exc fix`, the MCP server and the playground all fall out of one such front end. The architecture is cheap to adopt at day 1 and expensive to retrofit, which makes the retrofit the first task after 0.1 ships.

### Inferred static types, with `Any` only at the Python border

Sound gradual typing with deep wrappers has measured worst cases of **nearly 89× slowdown and "up to two orders of magnitude"** in Typed Racket ([Colyer on Takikawa 2016](https://blog.acolyer.org/2016/02/05/is-sound-gradual-typing-dead/)). A JIT can recover much of that cost ([Bauman et al. 2017](https://scholarworks.iu.edu/dspace/items/131d8f23-1943-45ae-86c3-28a6a526f0e0/full)), but a JIT is the multi-person-year effort a small team should avoid. Excession's D-009 matches the evidence. Level 0 is statically inferred, and `Any` exists only at the Python boundary with first-order (transient) checks. One refinement is warranted. Bidirectional local inference (annotate signatures where wanted, infer bodies) produces better error messages than global Hindley–Milner and keeps separate compilation possible. Crystal's whole-program inference is the cautionary case, since it blocked incremental builds ([Wikipedia: Crystal](https://en.wikipedia.org/wiki/Crystal_(programming_language))).

### Effects are the keystone, so keep them simple and fixed

OCaml 5's effect handlers cost a **mean 1% on code that does not use them** ([Sivaramakrishnan et al., PLDI 2021](https://arxiv.org/abs/2104.00250)). No controlled usability study of user-defined effects exists. Researchers name "full generality up front" as the main adoption barrier ([core.ac.uk](https://core.ac.uk/download/334516348.pdf)). Excession's fixed effect set (Network, Disk, Broker, AI, Random, Clock, Unknown, to which this plan adds Measure, Device, Egress and Stimulate) is exactly the restricted form the evidence supports. Effects are inferred at level 0 and shown on hover, required only on public signatures at level 1, and come with no user-defined handlers in 0.x. The effect system is the single most load-bearing feature in the vision. Purity licenses parallel loops and accelerator offload. `Measure` separates reversible from irreversible quantum code. `AI` makes model calls typed and logged. `Egress` makes neural-data flow checkable. Getting effects right in 0.2 therefore matters more to the whole plan than any other release.

### Value semantics now, Perceus reference counting later

Perceus-style precise reference counting with reuse is the best-evidenced route to "no visible memory management, no GC pauses, near-C speed". In the Perceus artifact's red-black-tree run, **C++ came in at about 0.97× of Koka's time and Swift's ARC at about 7.23×** ([Perceus artifact](https://hub.docker.com/r/daanx/pldi-perceus)). Lean 4 ships the same design and compiles to C ([Ullrich & de Moura](https://arxiv.org/pdf/1908.05647v2.pdf)). Mutable value semantics "bans sharing instead of mutation", so reference counting never meets user-visible cycles ([Racordon et al. 2022](https://arxiv.org/abs/2106.12678)). D-010 should therefore decide value semantics plus Perceus RC, with an explicit `Arena[T]` for graphs.

The choice also has an urgent consequence that the current SPEC misses. The 0.1 compiler emits Python, and Python lists and records have reference semantics. If 0.1 lets `var b = a; b.append(3)` change `a`, the 0.3 C back end cannot adopt value semantics without breaking golden tests, which violates D-007. The cheap fix belongs in step 1a. Values bound with `let` are deeply immutable, so sharing them is unobservable. The Python output copies a container only when it is bound into a `var` or passed to a mutating parameter. Three golden tests pin this down.

### Back ends are text emitters that feed existing compilers

The 2025–26 trend is two back ends: a fast one for development and an optimizing one for release. Zig's self-hosted debug back end compiled hello-world in **275 ms against LLVM's 918 ms**, and it cut a full compiler build from **75 s to 20 s** ([Zig devlog 2025](https://ziglang.org/devlog/2025/)). For a small team, the cheapest route to native speed is compiling to C, as Nim, Koka and Lean 4 do. Compiled Python-like code can be very fast. Codon reports an NPBench geometric mean of 2.4× over CPython, and an independent tester saw 115× only after adding the release flag ([USENIX ;login:](https://usenix.org/publications/loginonline/codon-python-compiler-update)). Full Python compatibility, however, drags in Python's dynamism and breaks speed. Mojo 1.0 is "not a drop-in replacement" ([InfoWorld](https://www.infoworld.com/article/4173158/first-look-at-mojo-1-0.html)).

This yields a back-end strategy that respects Rule 7 (standard library only). The Python-hosted front end lowers to one mid-level Excession IR, and the IR is printed as text for four consumers. The first is Python, which serves as the development tier, the reference oracle, the interop layer and the browser playground through Pyodide. The second is C, compiled by whatever cc, clang, gcc or `zig cc` the machine has. C gives native speed, reaches WebAssembly through clang, and reaches CompCert for the certified profile. The third is StableHLO text for accelerators, and the fourth is OpenQASM 3 or QIR text for quantum targets. None of these requires linking LLVM or MLIR. The heterogeneous-hardware evidence says the same thing: emitting text to `iree-compile` or XLA "works from any host language", whereas linking MLIR's C++ API means tracking LLVM HEAD at about one engineer's permanent cost.

The research note recommends Rust as a host language. That conflicts with Rule 7, and the plan sides with Rule 7 for three reasons. A pure-Python toolchain runs unmodified in the browser. It installs anywhere Python does. And self-hosting or rewriting has a measured price: Go's mechanically translated compiler first ran about 10× slower ([Pike, "Go in Go"](https://go.dev/talks/2015/gogo.slide)), and Roc's rewrite cost more than a year of visible progress. The switch rule is the L3 compile-latency row. If a Python front end misses its targets at 1.0, the front end is ported to Excession and compiled through the C back end.

## Hardware and quantum demand stated parallelism, measured placement and honest tolerances

### Thirty years say "express the parallelism; let the compiler map it"

Keshav Pingali calls automatic parallelization outside dense vector loops "a complete failure" ([Pingali, DOE ASCR](https://science.osti.gov/-/media/ascr/pdf/research/cs/Programming_Challenges_Workshop/Keshav-Pingali.pdf)). Saman Amarasinghe gives the reason: "the sequential description hides the parallelism, which requires heroic analysis", and the SUIF compiler that tried reached about 250K lines ([Amarasinghe, DOE ASCR](https://sc.osti.gov/-/media/ascr/pdf/research/cs/Programming_Challenges_Workshop/Saman-Amarasinghe.pdf)). What works is expressed parallelism the compiler can trust. Examples are Cilk and Rayon work-stealing fork-join, where Rayon's `par_iter()` is safe whenever it type-checks ([Rayon](https://github.com/rayon-rs/rayon)), and JAX's `jit`/`vmap`, which works only because traced functions must be pure ([JAX sharp bits](https://docs.jax.dev/en/latest/notebooks/Common_Gotchas_in_JAX.html)). VISION items 11 and 14 are therefore delivered in the restricted form history supports. The programmer writes `par for`, `map`, reductions with a declared associative operator, and whole-array operations, while effects prove purity. The runtime chooses cores, SIMD width and device, and `--explain-placement` shows what it chose and why. Arbitrary sequential loops with mutation are never promised a speed-up.

VISION 14's concurrency side follows from the same foundation. Value semantics means tasks never share mutable state, so data-race freedom holds by construction. The only shared mutable state is an explicit `Shared[T]` behind a mutex or atomic, which matches Rust's Send/Sync idea without lifetimes. Tasks live inside `scope` blocks, so they cannot leak. I/O suspension follows from effects (a function that `uses Network` may suspend), which avoids the async/await "function colouring" split. Supervised processes in the Erlang style exchange values by copy. The Python back end can honestly offer only I/O concurrency on threads and process-based parallelism for pure functions above a calibrated size. Native work-stealing and fibers arrive with the C runtime.

### Accelerators are reached through StableHLO and PJRT, not new back ends

A new language reaches TPUs by one route: emit StableHLO and hand it to XLA through the PJRT plugin interface. The same interface covers NVIDIA, AMD and CPU plugins ([OpenXLA PJRT](https://openxla.org/xla/pjrt/pjrt_integration)). IREE covers CUDA, ROCm, Vulkan and Metal for linalg or StableHLO input ([IREE deployment configurations](https://iree.dev/guides/deployment-configurations/)). Version skew is the real-world hazard. jax-metal broke on JAX ≥0.5.1 with a StableHLO bytecode mismatch ([Apple forums](https://www.developer.apple.com/forums/thread/808881)), and only StableHLO "portable artifacts" carry compatibility guarantees ([StableHLO compatibility](https://openxla.org/stablehlo/compatibility)). Small problems lose on accelerators. NVIDIA tells developers to assume **about 1–5 µs of overhead per kernel launch** ([NVIDIA CUDA Graph docs](https://docs.nvidia.com/dl-cuda-graph/cuda-graph-basics/quantitative-benefits.html)). Even CUDA Graphs gave no speed-up in **82 of 416** PyTorch-generated graphs ([PyGraph](https://arxiv.org/pdf/2503.19779)). The offload threshold must therefore be measured per machine at install time, not hard-coded. Portability claims also run ahead of data. Mojo's Apple GPU support was "initial" in September 2025 ([Modular 25.6](https://www.modular.com/blog/modular-25-6-unifying-the-latest-gpus-from-nvidia-amd-and-apple)). An independent cross-vendor Triton benchmark found LLM-generated kernels trailing autotuned ones by about 20–50% ([Red Hat 2026](https://next.redhat.com/?p=4240)).

### "Identical results on every device" holds only for exact types

VISION 11 asks for identical results on every device. The evidence allows that literally only for integers, Money and fixed-point values. Reordering FP64 sums changes results by up to about 3×10⁻¹⁴ at 10⁶ elements. In a GNN training test, **all 1,000 trained models had unique weights** ([ORNL, arXiv 2408.05148](https://arxiv.org/html/2408.05148v3)). The same study shows determinism is cheap in hand-written reductions, at **0.2–7.8% slower** than the fastest atomic variant. It is expensive in framework scatter operations: deterministic `index_add` ran **12.6× slower** on H100. The decided contract therefore has three parts. Exact types are bit-identical everywhere. Floats follow IEEE semantics per operation, with a documented tolerance per dtype across devices. A `strict` mode forces fixed-order reductions, no FMA contraction and an explicit matmul precision, with no silent bf16. Golden tests compare every device against the CPU reference within the declared tolerance. This delivers the vision goal in its strongest form that physics and IEEE-754 permit.

### Quantum: linear qubits, OpenQASM 3 first, never a paid QPU by default

By late 2026 the quantum stack has settled into three layers. Python-embedded kernel languages sit on top: Qiskit, CUDA-Q, Guppy, Catalyst, Qrisp and the QDK. Two interchange formats sit in the middle, and MLIR internals sit underneath. Guppy shows that the right language idea is ownership. It has "linear typing and ownership tracking", enforces no-cloning, and makes `measure` consume the qubit and return a `bool` ([Quantinuum Guppy](https://www.quantinuum.com/blog/guppy-programming-the-next-generation-of-quantum-computers)). Silq showed that automatic uncomputation, made safe by types, gives programs that need about half the quantum primitives of Q# and Quipper ([Silq, PLDI 2020](https://pldi20.sigplan.org/details/pldi-2020-papers/47/Silq-A-High-Level-Quantum-Language-with-Safe-Uncomputation-and-Intuitive-Semantics)).

For compatibility, the widest reach for the least work is **OpenQASM 3 text**. Amazon Braket accepts it on all gate-based devices ([Braket docs](https://docs.aws.amazon.com/braket/latest/developerguide/braket-openqasm.html)), and Microsoft's QDK compiles it to QIR for Azure Quantum ([MS Learn](https://learn.microsoft.com/en-us/azure/quantum/qdk-openqasm-integration)). QIR's profile ladder (Base, Adaptive RI, RIF, Adaptive, Unrestricted) gives a compile-time capability check ([MS Learn profiles](https://learn.microsoft.com/da-dk/azure/quantum/quantum-computing-target-profiles)).

Hardware limits shape the messaging. Quantinuum's Helios has **98 physical qubits with 99.921% two-qubit fidelity**, vendor-reported ([Quantinuum Helios](https://quantinuum.com/blog/introducing-helios-the-most-accurate-quantum-computer-in-the-world)). IBM's fault-tolerant Starling is a 2029 roadmap item, on a page that says plans "may change or be withdrawn" ([IBM roadmap](https://ibm.com/roadmaps/quantum/2026)). Microsoft's Majorana claim remains disputed ([Science News](https://sciencenews.org//article/microsoft-topological-quantum-majorana)). Excession should therefore promise "write, type-check, simulate and submit quantum kernels", not quantum speed-ups.

The design costs almost nothing extra if it reuses machinery the plan already builds. A `Qubit` is one more linear `resource` type, like a GPU buffer or a file handle. `measure` carries the `Measure` effect. Only reversible (`qfree`) code may be auto-uncomputed or auto-adjointed. A QPU is a device with a capability descriptor, reached by an asynchronous job, and is never selected automatically when it is billable. A built-in statevector simulator fits within Rule 7: 16 qubits is 65,536 complex amplitudes, which pure Python handles. Tests use Selene-style replay of injected measurement outcomes plus statistical assertions.

## What the evidence actually supports about friendliness and AI

### Syntax choices measurably matter, but only on defined tasks

Randomized trials show syntax affects novices. In Stefik and Siebert's study, **Perl and Java novices were no more accurate than novices using "Randomo", a language with randomly chosen keywords**, while Python, Ruby and Quorum users did better ([Stefik & Siebert 2013](https://www.vidarholen.net/~vidar/An_Empirical_Investigation_into_Programming_Language_Syntax.pdf)). Indentation has a large effect on reading time (partial η² = .832) ([Morzeck et al. 2023](https://www.scitepress.org/Papers/2023/120875/120875.pdf)). C++ lambdas measurably hurt students ([Uesbeck et al. 2016](http://www.egr.unlv.edu/~matt/publications/pdf/p760-uesbeck.pdf)). Static types help with undocumented APIs and maintenance ([Hanenberg et al. 2014](https://link.springer.com/doi/10.1007/s10664-013-9289-1)), and documentation increases that gain further ([Endrikat et al. 2014](https://www.inf.unibz.it/~rrobbes/p/ICSE2014-docstypes.pdf)). The evidence base is small, made up of short tasks with students, so it supports claims of the form "measured on task X with population Y" and nothing broader. Repository-mining claims that "language X has fewer bugs" largely failed reproduction ([Berger et al. 2019](https://doi.org/10.1145/3340571)). This means "friendlier than Python" can only become a public claim after a preregistered study. A Randomo placebo arm and Token Accuracy Maps are a cheap, published protocol for that study.

### Error messages: expert-written, frequency-ranked, structured

Results on enhanced error messages conflict. Becker's Decaf enhanced **30 message types covering 78.7% of observed errors** and reduced errors and repeated errors ([Becker 2016](https://www.researchgate.net/publication/303939858_An_Effective_Approach_to_Enhancing_Compiler_Error_Messages)). Denny et al. and Pettit et al. found no effect, and Prather's think-aloud study found students did read the messages ([Prather et al. 2017](https://digitalcommons.acu.edu/info_tech_computing/4/)). The most useful recent result: across **106 novices, GPT-4 explanations beat stock messages on time-to-fix in only 1 of 6 tasks, while hand-written expert messages beat both** ([Santos & Becker 2024](https://arxiv.org/abs/2409.18661)). Barik's 68 professional developers preferred messages with a proper argument structure, and accepted a weaker structure if the message offered a fix ([Barik et al. 2018](https://www.microsoft.com/en-us/research/publication/how-should-compilers-explain-problems-to-developers/)). "Friendlier than Python" is also a moving target, because Python 3.10–3.13 added Elm-style suggestions ([Python 3.12 what's new](https://docs.python.org/3/whatsnew/3.12.html#improved-error-messages)).

Excession's D-012 design (code, location, plain sentence, fix as code, vocabulary limited by level) is well aligned with this evidence. Three additions follow from it. First, rustc's **applicability levels** (MachineApplicable, HasPlaceholders, MaybeIncorrect) on every fix, emitted as JSON ([rustc dev guide](https://rustc-dev-guide.rust-lang.org/diagnostics.html)), so `exc fix` and AI agents know which fixes are safe to apply. Second, a message catalog keyed by code, so translations and `exc explain` share one source. Third, opt-in local logging of error frequency, so the next 30 messages written are the ones that cover most real errors.

### English-likeness helps reading, not thinking

Neuroimaging separates reading code from understanding it. Code comprehension runs mainly on the domain-general multiple-demand network, and the language network responds "weakly or not at all" ([Ivanova et al., eLife 2020](https://elifesciences.org/articles/58906.pdf)). Working memory holds about four chunks ([Cowan 2001](https://doi.org/10.1017/S0140525X01003922)). Full-word identifiers were understood about 19% faster than abbreviations ([Hofmeister et al. 2017](https://doi.org/10.1109/SANER.2017.7884623)). English-like surface syntax over an imperative core has repeatedly turned out "readable but unwritable". That is AppleScript designer William Cook's verdict ([Cook 2007](https://doi.org/10.1145/1238844.1238845)). The successes (SQL, Inform 7) came from a fitting domain model, not from English word order.

D-002 should therefore deliver VISION item 2 as a closed, unambiguous form. A fixed set of reserved label words (`of, to, from, at, by, with, into, over, per`) can appear in function signatures, which generalizes the phrase forms SPEC already gives built-ins (`split x into n`, `convert x to EUR at r`). A single statement may take a trailing `if`. With those two rules, VISION's own line `buy 3 shares of SPY if price < average(closes over 200 days)` parses exactly one way once `buy` is declared with an `of` label. The remaining big cognitive wins come from locality: immutability by default, no hidden aliasing, explicit effects, shallow nesting. They do not come from more prose.

### Localization, voice and screen readers favour a canonical tree with skins

Non-native English speakers report barriers with English keywords, docs and error messages ([Guo 2018](https://doi.org/10.1145/3173574.3173970)). Localized Scratch learners picked up blocks faster ([Dasgupta & Hill 2017](https://doi.org/10.1145/3051457.3051464)). Hedy reached **54 human languages by 2024** with per-level, per-language grammars ([Hermans, ICPEC 2024](https://drops.dagstuhl.de/storage/01oasics/oasics-vol122-icpec2024/OASIcs.ICPEC.2024.1/OASIcs.ICPEC.2024.1.pdf)). Blind developers struggle with structure navigation and with whitespace-significant syntax, and benefit from structural navigation ([Potluri et al. 2018](https://doi.org/10.1145/3173574.3174192)). Voice programmers use command grammars, not dictated prose ([Begel & Graham 2006](https://doi.org/10.1109/VLHCC.2006.9)).

One mechanism serves all of these: the canonical lossless tree stays English and indentation-based, and reversible **skins** render it differently. A localized keyword skin serves learners in other languages. An explicit `end if` skin serves screen readers. A spoken-name skin gives every token one pronounceable name. Round-trip tests guarantee that diffs, tooling and the standard library never fork. Translated error catalogs come first, because errors are the biggest win for non-English speakers.

### A new language starts as a no-resource language for AI

LLM accuracy tracks training data. A 2026 study reports pass rates of **0–1% on "no-resource" languages** before any intervention ([arXiv 2606.16827](https://arxiv.org/pdf/2606.16827), figures seen in a snippet only). Test-validated synthetic data (MultiPL-T) **doubled Racket and OCaml scores and brought Lua to parity with Python**. Transfer worked best between languages close to Python, and it hurt OCaml ([MultiPL-T](https://arxiv.org/abs/2308.09895)). GitHub describes a "convenience loop" in which AI makes popular languages easier still ([InfoQ 2026](https://infoq.com/news/2026/03/ai-reshapes-language-choice/)). AI assistance also raised novices' immediate correctness from **44.4% to 80.1% with no significant retention benefit** ([Kazemitabaar et al. 2023](https://arxiv.org/pdf/2302.07427)), and it can widen the gap between stronger and weaker students ([Prather et al. 2024](https://arxiv.org/pdf/2405.17739)).

Four consequences follow for being AI-native. First, every deviation from Python must buy a bug class, as `let`/`var` and Bool-only conditions do. Purely cosmetic deviations, such as dropping the block colon, cost model accuracy until a corpus exists, so the policy is "tolerant input, canonical output": Python habits produce errors whose machine-applicable fixes `exc fix` applies. Second, the compiler becomes the agent's teacher through JSON diagnostics, an `exc mcp` server built on the LSP engine (the gopls pattern ([gopls MCP](https://go.dev/gopls/features/mcp))), llms.txt and per-error Markdown pages. Third, the project publishes a compiler-validated corpus, a MultiPL-E port of HumanEval, so future models learn Excession. Fourth, the scorecard reports unassisted, AI-assisted and retention results separately, because they diverge.

## Implants and BCIs demand a certified profile, not marketing

As of December 2026, **no implanted BCI for paralysis has FDA marketing approval**. The only PMA-approved closed-loop neural implant is NeuroPace RNS for epilepsy, approved in 2013 ([BCI FDA tracker](https://bciintel.com/bci-fda-approval-tracker/)). Hardware dominates real-world risk. Synchron paused enrollment in November 2026 over a lead-cable issue ([MDDI](https://www.mddionline.com/neurological/synchron-s-bci-trial-pause-what-went-wrong-with-stentrode)). Paradromics's first implant follows its participant for six years ([Business Wire](https://www.businesswire.com/news/home/20260617963732/en/Paradromics-and-University-of-Michigan-Complete-First-Connexus-BCI-Implantation-for-the-FDA-Approved-Connect-One-Clinical-Study)), so implant software must stay maintainable for a decade.

Bandwidth is approaching the human output ceiling, not exceeding it. A speech BCI sustained **97.5% accuracy over 8.4 months at about 32 words per minute** ([Card et al., NEJM 2024](https://pubmed.ncbi.nlm.nih.gov/39141853/)). BrainGate typing reached **110 characters per minute with a 1.6% word error rate** in 2026 ([Brown](https://www.brown.edu/news/2026-03-16/braingate-rapid-communication)). Neuralink claims 11.32 bits/s for cursor control, not peer-reviewed ([letsdatascience](https://letsdatascience.com/news/neuralink-reports-1132-bps-cursor-control-record-9e4805db)). Inner speech decodes at up to 74% accuracy, and a mental password that gates decoding was recognized more than 98% of the time ([Stanford Medicine](https://med.stanford.edu/news/all-news/2025/08/brain-computer-interface.html)). Language models supply most of the information in these decoders. A language meant for BCI or voice input therefore needs a small, low-perplexity grammar a decoder can use as a prior. It also needs a **confirm-before-commit** rule, so that no decoded or LLM-derived intent triggers an irreversible effect directly.

Regulators certify devices and processes, not languages. IEC 62304 Class C, ISO 14971 risk files and FDA section 524B cybersecurity rules (which require an SBOM ([Federal Register 2025](https://www.govinfo.gov/content/pkg/FR-2025-06-27/html/2025-11669.htm))) all apply whatever language is used. The precedent for a new toolchain is Ferrocene, whose Rust compiler was **qualified for IEC 62304 Class C** through TÜV SÜD, one platform at a time ([Ferrous Systems](https://ferrous-systems.com/blog/ferrocene-achieves-iec-62304-qualification/)). Historically, most medical-device software failures were logic or requirements faults: 242 of 3,140 recalls in 1983–1997 were attributed to software ([Wallace & Kuhn 2001](https://doi.org/10.1142/S0218539301000530)). Neural data is now legally "sensitive" in Colorado, California, Montana and Connecticut ([KFF Health News](https://kffhealthnews.org/mental-health/colorado-california-montana-states-neural-data-privacy-laws-neurorights/)), and UNESCO adopted a non-binding neurotechnology ethics standard in November 2025 ([UN News](https://news.un.org/en/story/2025/11/1166277)).

VISION 13 is therefore delivered as `mode certified`, a subtractive profile of the same core. It allows no heap after initialization, bounded loops and recursion, and no Python, AI, Network or Unknown effects. It requires checked or proven arithmetic, provides fixed-point and physical-unit types (µA, µC/cm², Hz), and proves contracts through an optional external SMT solver. `Neural` and `Personal` labels can leave the device only through an `Egress` effect that requires a `Consent` capability value. Output is MISRA-oriented C that CompCert can compile, with reproducible builds, an SBOM and requirement-ID traceability.

The profile must state plainly what a language cannot do. It cannot fix electrodes, decoder accuracy, wrong requirements or downstream consent, and it confers no regulatory approval. Clinical "AI chip implants" for cognitive augmentation do not exist as of December 2026, and Excession's materials must not imply otherwise.

## Credibility comes from measured rows and visible governance

### Benchmarks: per-task ratios, confidence intervals, idiomatic baselines

SCORECARD.md already follows Kalibera and Jones ([ISMM 2013](https://kar.kent.ac.uk/id/document/3127886)), and the evidence supports four additions. First, report start-up and steady state separately, because **at most 43.5% of VM/benchmark pairs consistently reached a steady state** in Barrett et al.'s 3,660 process runs ([Barrett et al. 2017](https://arxiv.org/abs/1602.00602v6)). Second, vary environment size as the Benchmarks Game does, since environment size and link order alone can flip conclusions ([CLBG method](https://benchmarksgame-team.pages.debian.net/benchmarksgame/how-programs-are-measured.html)). Third, publish raw data. Fourth, make no energy ranking: after controlling for cores and memory activity, language implementation has no significant effect on energy beyond execution time ([van Kempen et al.](https://arxiv.org/abs/2410.05460)). The existing idiomatic-baseline rule matches the CLBG's own caveat that its programs are "crowd-sourced by a changing, self-selected group".

### Governance: an honest BDFL, an AI team as input, a public record

Young languages are effectively run by one person, and that works when the process is visible. Python's PEP 13 shows the succession path from BDFL to an elected council ([PEP 13](https://peps.python.org/pep-0013/)). Elm shows the failure mode. Its users could not see "any records of the core team's decision making process" and lost an escape hatch they depended on ([Plant 2020](https://lukeplant.me.uk/blog/posts/why-im-leaving-elm/)). Excession already has the antidote, with public `debates/` and `decisions.md`. What it lacks is a GOVERNANCE.md stating that Murat decides and that the AI team is an input, not a governing body.

Independent funding is modest. The Zig Software Foundation took in **$670,672.59 and spent $520,748.91 in 2024, 92% of it on contributors** ([ZSF 2025 report](https://ziglang.org/news/2025-financials/)). Gleam's lead earned "less than half the median London lead developer salary", with one sponsor providing about half ([Gleam v1](https://gleam.run/news/gleam-version-1/)).

AI-built projects in 2026 were judged on reproducibility. Anthropic's 16-agent C compiler (about 2,000 sessions, just under $20k, about 100k lines of Rust) earned credibility through external test suites and by compiling Linux, SQLite and Doom ([Anthropic Engineering](https://www.anthropic.com/engineering/building-c-compiler)). It drew backlash when issue #1 reported that the README's hello-world did not build ([The Register](https://www.theregister.com/2026/02/13/anthropic_c_compiler)). Its own lesson is "the verifier must be nearly perfect". Cursor's agent-built browser was rated 1.3/5 for maintainability ([SIG](https://www.softwareimprovementgroup.com/blog/quality-of-fastrender/)). Zig bans LLM-written contributions outright ([Simon Willison](https://simonwillison.net/2026/Apr/30/zig-anti-ai/)).

The credible frame for Excession follows from these cases: "a language designed by Murat, implemented by an AI debate team he directs and reviews". The headline is the test suite, external oracles (CPython, a C compiler, Qiskit's parser, NumPy) serve as verifiers, the quick start is executed in CI on clean machines, and every launch post carries a known-limitations section. The trademark policy should copy Rust's final permissive one ([Rust trademark policy](https://rustfoundation.org/policy/rust-trademark-policy)) and be published as a draft for comment, avoiding Rust's 2023 backlash ([DevClass](https://devclass.com/2023/04/11/dont-call-it-rust-community-complains-about-draft-trademark-policy-restricting-use-of-word-marks/)).

## Every open question, decided

Each row is a decided default under Murat's mandate. Each names the measurement that would change it and the release it lands in. IDs D-002 to D-022 answer `debates/decide-1-brief.md`. D-023 onward are new decisions that plan-1 should record. Murat has the final say on every row.

| ID | Decision (default, Status: decided) | Main evidence | Switch rule | Release |
|---|---|---|---|---|
| D-002 | One canonical form. Closed reserved label set (`of to from at by with into over per`) lets user functions be called as phrases (`buy 3 shares of SPY`). A trailing `if` is allowed on a single statement. `of` directly after a `%` literal is the percent operator; elsewhere it is a label (lexical rule). No `unless`, no free word order. `exc fmt` picks block vs trailing form deterministically. | AppleScript/COBOL vs Inform 7/ACE; SPEC's existing `split…into`, `convert…to…at` | If the LLM-proxy fix rate on the new seeded phrase errors S-14..S-16 is below Python's rate on comparable errors, shrink the label set | 0.2 |
| D-010 | Value semantics everywhere (D-033). C back end: non-atomic RC with Perceus-style drop/reuse, copy-on-write collections, `inout` parameters, inferred moves, `Arena[T]` for graphs, no user-visible lifetimes. Certified profile: no heap after initialization. | Perceus, Lean 4, Hylo MVS; Rust learnability cost | L4 p99.9 pause >1 ms → budgeted deferred frees become default. B3 >2× idiomatic Rust → arena inference for that allocation pattern | 0.3 |
| D-015 | Multiple dispatch = static overloading on all argument types plus traits, with a coherence rule (an overload lives with its function or its type) and ambiguity reported at definition. No open runtime multimethods. SQL → query comprehensions. Prolog → stratified Datalog library with no cut. Macros → none in 0.x; restricted hygienic macros in 1.x. | Julia correctness debt, Fortress dispatch vs VM, Prolog cut, Scala implicits | If 3 real programs need open extension, add dynamic dispatch on the first argument only through trait objects | 0.4 / 0.5 / 1.x |
| D-017 | Toolchain uses the standard library only; remove the sharedlib imports from `excession/__main__.py`; generic code is copied into sharedlib, never imported (Murat's order). | Public product; Rule 7 | None (owner decision) | now |
| D-019 | Hardware: 0.1 detects (probe, never fail) and reports, and runs pure `par` over processes above a calibrated size. 0.3: C thread pool plus SIMD multiversioning from the `exc hw` profile. 0.5: pure array functions → StableHLO → user-installed JAX/PJRT (GPU/TPU), with cost-model placement and CPU fallback. 1.x: IREE for Metal/Vulkan; NPUs through vendor runtimes. Public claim "uses your GPU" only from device rows on ≥2 vendors. | Pingali/Amarasinghe; PJRT; launch overhead; jax-metal skew | Placement picks the slower device in >10% of the size sweep → recalibrate the model; StableHLO path fails on a vendor → that vendor moves to the IREE route | 0.1 / 0.3 / 0.5 / 1.x |
| D-020 | Quantum: `Qubit` is a linear `resource`. `quantum fn` kernel subset. `measure` consumes the qubit, returns Bool, and carries the `Measure` effect. Auto-uncompute and adjoint only for `qfree` code. Emit OpenQASM 3 first and QIR Base next. Built-in statevector simulator with replay. Cloud providers through optional Python packages. A billable QPU is never auto-selected. | Guppy, Silq, Braket/QDK formats, 2026 hardware limits | A provider rejects valid QASM3 features → emit the provider's profile subset; QIR Adaptive is added when a target used by users needs loops | 0.6, Adaptive 1.x |
| D-021 | Human interface: locality rules (max nesting lint, full-word names in stdlib, no garden-path grammar), translatable error catalog from 0.2, reversible skins (localized keywords, explicit-end, spoken names) in 0.8, Unicode identifiers with bidi/confusable lint. Implants: `mode certified` as above. | Ivanova, Cowan, Hedy, Guo, CodeTalk, Ferrocene, IEC 62304 | A skin round-trip failure blocks its release; "friendlier" claims only after the H3 RCT row | 0.2 / 0.7 / 0.8 |
| D-022 | Concurrency (VISION 14), layered. (1) `par for`/`map`/`reduce` over pure code, work-stealing. (2) Structured tasks: `scope` + `spawn`, so tasks cannot outlive their scope. (3) Suspension driven by effects, with no async/await colouring. (4) Channels. (5) Supervised processes exchanging values. (6) Distributed processes, same API. Races are impossible by value semantics; shared mutation only through `Shared[T]` (mutex/atomic). Python back end: threads for I/O, processes for pure CPU work. C back end: fibers plus work-stealing. | Cilk/Rayon, Erlang, Pony, OCaml 5 effects, Pike on concurrency vs parallelism | If the measured speed-up on pure workloads is below 0.5×cores at the calibrated size, raise the threshold; if CPython free-threading is the default at 0.3 time, switch the Python back end from processes to threads | 0.1 / 0.2 / 0.3 / 0.5 / 1.x |
| D-023 | Compiler host stays Python (stdlib). Back ends are text emitters (Python, C, StableHLO, OpenQASM 3/QIR) fed by one mid-level IR. No linking of LLVM or MLIR in 0.x. | Zig/Lean/Koka; MLIR cost; Go 1.5, Roc rewrite | L3 cold >200 ms/1k lines or incremental >100 ms at 1.0 → self-host the front end via the C back end. C back end >2× idiomatic C for C-level reasons → add LLVM IR text emission | 0.3 / 1.0 |
| D-024 | Front end: lossless red–green syntax tree plus query engine keyed by item paths, retrofitted immediately after 0.1, before any 0.2 feature. | Roslyn, rust-analyzer, salsa | None; prerequisite | 0.2 |
| D-025 | Diagnostics: one data model (code, spans, message id, fixes with applicability) rendered as text, LSP and JSON; catalog file; `exc explain`; opt-in local error-frequency log. | rustc, Decaf, Santos & Becker | A message type covering >2% of logged errors with an A1 fix rate below its peers is rewritten first | 0.1 / 0.2 |
| D-026 | Numerics: exact types bit-identical on every device; floats IEEE per operation with documented per-dtype tolerance across devices; `strict` mode; explicit matmul precision. | ORNL 2024, PyTorch docs | A device exceeding tolerance on golden tests is disabled for that dtype until fixed | 0.3 / 0.5 |
| D-027 | Beachhead: money-correct automation and data scripts (ledgers, trading rules, personal finance, CSV/series work). Flagship stdlib modules `money`, `ledger`, `series` plus a backtest example. Not tied to any other swhouse project. | TypeScript lesson (what the host cannot absorb); Rails, R, Lua domain capture | If the 0.4 announcement draws <100 users trying the money tour (playground counter, opt-in), re-run the beachhead debate with data | 0.2–0.4 |
| D-028 | Packages: `exc.toml` with `edition = "2027"`, lockfile with SHA-256 hashes, git dependencies, no own registry in 0.x; Excession modules published as wheels to PyPI with trusted publishing. | Gleam reusing Hex, uv, crates.io OIDC | Own registry when >200 Excession packages exist | 0.4 |
| D-029 | Governance: GOVERNANCE.md (Murat decides; AI team advises; succession note), EEP proposal template, CONTRIBUTING.md (0.x: issues and EEPs welcome, no outside code PRs; disclosure rules), TRADEMARKS.md draft for comment, no foundation until donations exceed one full-time salary or 3 companies use Excession in production. | PEP 13, Elm, Zig AI ban, Rue, Rust 2023 | Open code PRs when the CI and differential tests make external review cheap (0.4) | 0.1 / 0.4 |
| D-030 | Claims: every feature is labelled shipped / in progress / planned; a test rejects superlatives without a scorecard-row id; quick start runs verbatim in CI; public announcement at 0.4 (playground, LSP, tour), not before; launch post carries known limitations and a transparency log (debates, models, subscription cost). | V, Mojo, Carbon, Anthropic compiler, Gleam v1 | None; policy | 0.1 / 0.4 |
| D-031 | AI-native input: tolerant input, canonical output. Python habits (`:` after a header, `%` as modulo, truthiness, `None`, bare assignment) stay errors but carry machine-applicable fixes, and `exc fix --python-habits` applies them. | MultiPL-T transfer; Python-close syntax | If A2 shows >25% of LLM failures are Python-habit syntax after fixes are applied, add those habits to the parser as fix-and-warn | 0.2 / 0.4 |
| D-032 | AI effect: `ask` returns `Result`, is logged (model, prompt hash, latency, cost if known), has a timeout, is never silent, and uses a user-configured provider (any HTTP endpoint via `urllib`). Tests use a fake provider. The toolchain itself never calls an AI. | VISION "AI calls as a typed effect"; D-017 | None | 0.2 |
| D-033 | Value semantics are fixed now for lists and records: assignment, argument passing and returns behave as copies. Python output copies only when a value is bound into a `var` or passed to a mutating parameter. | D-007 cross-back-end parity; Hylo | None; semantic commitment | 0.1 |
| D-034 | Interop: Python→Excession in 0.1; Excession→Python as a wheel in 0.4; C via `extern fn` in `unsafe` in 0.3; C header import in 0.5; C++ in 1.x. | Kotlin, Zig, Mojo, PyO3 | None | 0.1–1.x |
| D-035 | Feature admission (Hoare): a feature enters only with a VISION item, cited evidence, golden tests, an error code for its misuse, a Cognitive Dimensions note, and an update to the "not in this release" list. | Hoare, PL/I, ALGOL 68 | None | now |
| D-036 | Type inference is bidirectional and local per function (refining SPEC's "HM-style"); public signatures are shown on hover; no inference across module boundaries. | Crystal build times; error quality | If novice tests show inferred public types confuse learners, require annotations at level 1 only (already true) | 0.1 |
| D-037 | Release train: from 0.1, a patch release every 4 weeks ships whatever passed; a minor version ships when its phase gate passes. Editions every 3 years after 1.0; behaviour switches kept ≥2 years. | C++ train, Java cadence, Go GODEBUG | None | 0.1 / 1.0 |

## The phased plan

### How to read the plan

The phases follow the critical path that the analysis exposes. Value semantics (D-033) must be fixed before 0.1 code exists. The lossless front end (D-024) must exist before 0.2 features. Effects (0.2) must exist before parallelism, arrays, quantum or the certified profile. The mid-level IR and C runtime (0.3) carry everything native. The human-evidence track runs in parallel from 0.4.

Sizes use the board's Fibonacci points; story #4 (all of 0.1) is 8 points. Every row is written so it can become one board story and one debate brief. Each brief should carry the same six parts: Murat's goal, the VISION items served, the decided defaults that apply, the acceptance tests that must pass, the measurement and switch rule, and the answer to "should this be in sharedlib?". Every row inherits the RULES.md engineering rules (standard library only, tests or it isn't done, nobody grades their own work). The sharedlib copy candidates are `money` (decimal, settle, split), `benchstats` (Kalibera–Jones plan, bootstrap CI), `hwprofile` (OS/CPU/GPU/NPU detection), `jsonrpc_stdio` (the LSP/MCP transport), `statevector` (a small quantum simulator) and `sbom` (SPDX writer).

### Phase 0: decide and harden the foundations (now, before step 1a builds)

Gate: `tests/test_docs.py` finds no "OPEN", "pending" or "needs Murat" anywhere in the docs, and every D-entry has a "Switch rule:" line.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P0-1 | Run decide-1 with this report's D-002…D-022, then record D-023…D-037 | decisions.md, SPEC.md, SCORECARD.md updated | Docs test above passes; every D-entry has Decision/Why/Dissent/Switch rule/Status | 3 |
| P0-2 | Add value-semantics golden tests (D-033) to SPEC before step 1a codes | 3 `excession`/`expect` pairs (list alias via `var`, record alias, mutation inside a function) | Pairs parse in test_docs; step 1a must pass them | 1 |
| P0-3 | Status labels and claims test (D-030) | Labels on SPEC features and README; `tests/test_claims.py` | The test fails on any of fast/faster/fastest/friendlier/friendliest/safest/best without a §6 row id | 2 |
| P0-4 | Feature-admission rule (D-035) and brief template | RULES.md section; `debates/brief-template.md` | Template has the six brief parts; the plan-1 brief uses it | 1 |
| P0-5 | Governance and contribution docs (D-029) | GOVERNANCE.md, CONTRIBUTING.md, TRADEMARKS.md (draft), `eep/0000-template.md` | Files exist; README links them; authorship lines intact | 2 |
| P0-6 | Scorecard extension | Rows and protocols for D1–D3 (devices), Q1–Q3 (quantum), A1–A3 (AI), H1–H3 (humans), C1–C2 (concurrency), each with a switch rule | test_docs checks every row has id, protocol, target and switch rule | 2 |

Phase 0 total: 11 points.

### Phase 1: 0.1, the first working version people can believe (step 1a + 1b)

Gate: a stranger clones the repo, runs the README quick start in under 60 seconds on any of 6 OS/CPU pairs, and every SPEC 0.1 pair and all 10 seeded errors pass.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P1-1 | Step 1a as briefed (lexer, parser, checker, Python codegen, source maps, examples, README) | `exc run/check/explain` | All 0.1 SPEC pairs pass, including P0-2; S-01…S-10 pass code + mention + fix_compiles + vocab_ok; no traceback ever shows generated `.py` | 8 |
| P1-2 | Diagnostic data model (D-025) | `exc check --format=json`, one object per line | JSON-schema test over all seeded errors; every fix carries an applicability; fix_compiles reads fixes from JSON | 3 |
| P1-3 | Step 1b installers and `exc hw` (D-019 0.1 part) | Installers, wheel, 6 standalone binaries, profile JSON v1 with a unified-memory flag | Faked tool outputs per OS; a missing tool never fails detection; install into a temp HOME runs hello | 8 |
| P1-4 | Clean-machine quick start in CI (D-030) | Workflow that executes README commands verbatim | Green on Linux/macOS/Windows × x86_64/ARM64 | 2 |
| P1-5 | First measured rows | B1–B4 vs CPython with checks on and off, L2, L3 cold; raw data in `bench/results/` | Budget ≤1.5× geomean, no task >3× (D-001); rows carry date, machine and versions | 3 |
| P1-6 | Pure `par for`/`map` on CPU processes (D-022 layer 1) | Conservative syntactic purity check (no print, interop, globals or captured `var`); threshold from `exc hw --calibrate` | Output identical to sequential on all golden tests; C1 row: speed-up with CI on a B2 variant; ≤5% slowdown below threshold | 5 |

Phase 1 total: 29 points.

### Phase 2: 0.2, meaning and safety (effects, money, phrases, structured tasks)

Gate: S-11…S-16 pass, VISION's trading line is a golden test, effects are inferred on every example, and the A1 row exists.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P2-1 | Lossless syntax tree plus query engine (D-024) | Red–green tree, item-path queries, spans stored separately | Byte-exact round trip on all examples and 10⁴ fuzzed files; a 1-line edit in a 5,000-line file re-checks in ≤100 ms | 8 |
| P2-2 | `exc fmt`, zero options | Formatter including the trailing-`if` rule | Idempotent on the corpus; every SPEC example is a fixed point | 5 |
| P2-3 | Money, units, %, dates, Ratio (D-008) | Types and literals; S-11…S-13 | L1 within 1.2× of Python `decimal`; 0 split-invariant violations in 10⁵ cases | 8 |
| P2-4 | Variants, `Option`, exhaustive `match`, `Result` with `?` | Grammar and checker | Missing-case error with a fix listing the cases; golden tests | 5 |
| P2-5 | Effects (fixed set) inferred; required on level-1 public signatures | `exc check --effects`; purity feeds `par` | 0 false "pure" verdicts on a 200-program adversarial set written by sonnet (red team) | 8 |
| P2-6 | Runtime contracts `requires`/`ensures` | Per-check switch; messages quote the contract | Golden tests; cost per check reported in the scorecard | 5 |
| P2-7 | Phrase calls and trailing `if` (D-002) | Label words in signatures; lexical `%…of` rule | VISION line golden test; a test proves the label table has no prefix conflicts; S-14…S-16 | 8 |
| P2-8 | AI effect `ask` (D-032) | Provider config, log file, fake provider | Every call logged; an unhandled `Err` is a compile error; timeouts tested | 5 |
| P2-9 | Structured tasks and channels (D-022 layers 2–4) | `scope`/`spawn`/`Channel[T]`, threads on the Python back end | No task outlives its scope (tests); sending a `Shared[T]` without a lock is a compile error | 8 |
| P2-10 | REPL, closures, comprehensions, generics, modules (multi-file `use`) | `exc repl` and language features | Golden tests for each | 8 |
| P2-11 | Error catalog and Python-habit fixes (D-025, D-031) | `messages/en.toml`; habit table with fixes | Lint: no inline message strings; each habit fix compiles | 3 |
| P2-12 | A1 row: LLM-proxy fix rate | Excession vs Python, Rust and Elm messages on S-01…S-16 | Row published, labelled "LLM proxy, not human data" | 3 |

Phase 2 total: 74 points.

### Phase 3: 0.3, the native fast path (IR, C back end, memory model, CPU parallelism)

Gate: every golden test with `since ≤ 0.3` passes on both back ends on 6 platforms, differential fuzzing shows 0 mismatches, and B1–B4 rows are published.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P3-1 | Excession IR (monomorphized, explicit copies and RC operations) | IR plus printer; both back ends consume it | Python back end regenerated from IR passes all tests | 8 |
| P3-2 | C back end for the typed subset; compiler discovery with fallback (D-023) | `exc build` → native binary | Golden parity on 6 platforms; no C compiler → Python run with a one-line explanation (tested with a faked PATH) | 13 |
| P3-3 | Memory runtime (D-010) | Perceus-style RC, COW, `inout`, `Arena[T]` | L4 and B3 rows; ASan/UBSan clean; 0 leaks under LSan on the corpus | 13 |
| P3-4 | 34-digit decimal runtime in C for Money | `exc_decimal.c` | 10⁶ random operations identical to Python `decimal` strings | 8 |
| P3-5 | Differential fuzzer (CPython as oracle) | Random typed-program generator | 0 output mismatches over 10⁵ programs per release | 8 |
| P3-6 | Native parallel runtime (D-022) | Work-stealing pool and fibers in C; SIMD multiversioning (x86-64-v2/v3/v4, NEON) from `exc hw` | C1/C2 rows with CI on B2/B4; Int results bit-identical; `strict` floats identical to sequential | 13 |
| P3-7 | Benchmark campaign | Idiomatic and fastest baselines in C, Rust, Go, Julia, Python, reviewed by a non-author; `exc bench` | Target ≤2× idiomatic C per task; a miss publishes the number and opens a performance story, with no claim | 8 |
| P3-8 | C FFI (`extern fn` in `unsafe`), generators (`yield`), self tail calls as loops | Features plus golden tests | Golden tests; `unsafe` use is visible in `exc check --unsafe` | 5 |
| P3-9 | Content-addressed build cache | Per-function C translation units keyed by hash | A 1-line edit recompiles one unit; L3-incremental ≤100 ms front end | 5 |

Phase 3 total: 81 points.

### Phase 4: 0.4, tools, AI-native support and the public announcement

Gate: playground and tour live, LSP in VS Code, signed binaries, claims test green, and the announcement post reviewed by Murat.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P4-1 | LSP inside `exc` (stdlib JSON-RPC) | Diagnostics, hover type and effects, go-to-definition, format, code actions | Scripted LSP sessions; p95 latency <100 ms on a 5,000-line file | 13 |
| P4-2 | `exc mcp` server on the LSP engine | Tools: check, explain, type-at, fix, test, format | A scripted agent repairs S-01…S-16 using only MCP tools | 5 |
| P4-3 | `exc fix` and `--python-habits` (D-031) | Applies MachineApplicable fixes only | Every applied fix compiles; never touches MaybeIncorrect fixes | 3 |
| P4-4 | Projects, editions, lockfile (D-028) | `exc new/add/build/test`, `exc.toml` with `edition = "2027"`, hashed lockfile | Lockfile reproduces the same tree on 3 OSes | 8 |
| P4-5 | Excession → Python wheels (D-034) | `exc build --wheel`; trusted-publishing workflow | `pip install` of a built wheel imports and runs from Python | 5 |
| P4-6 | Browser playground and 20-step tour (Pyodide runs the unmodified toolchain) | GitHub Pages site with share links; money tour first (D-027) | Every tour step passes in headless CI; cold load measured and published | 8 |
| P4-7 | Documentation for machines | llms.txt, llms-full.txt, a `.md` page per error code, AGENTS.md skill file | Every code has a page; every link resolves | 3 |
| P4-8 | Validated corpus and A2 row | HumanEval-164 ported (MultiPL-E style); pass@1 for ≥3 models, Excession vs Python; corpus released Apache-2.0 | Row published per model and date | 8 |
| P4-9 | Traits, methods on records, static overloading, restricted operator traits, property tests, doc generator (D-015) | Features plus `exc doc` | Ambiguous overloads rejected at definition (tests); doc pages built for the stdlib | 13 |
| P4-10 | Editor grammars | TextMate and tree-sitter grammars; VS Code extension bundling the LSP | Highlighting tests on all examples | 5 |
| P4-11 | Signed binaries | Apple notarization, Windows signing (Murat buys the certificates) | No Gatekeeper or SmartScreen "unknown publisher" warning on the test machines | 3 |
| P4-12 | Public announcement (D-030) | Murat's post: status labels, known limitations, transparency log, scorecard links | All gates above green; no unsupported superlatives (claims test) | 2 |

Phase 4 total: 76 points.

### Phase 5: 0.5, arrays, accelerators, supervision and portability

Gate: device rows D1–D3 exist on at least two GPU vendors plus one TPU run, placement is explained, and every array golden test passes on every available device within the declared tolerance.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P5-1 | `Array[T]` with static or bounded shapes, whole-array ops, reductions with an associative operator, structure-of-arrays layout | Types, stdlib, golden tests | 50 array golden tests | 13 |
| P5-2 | CPU lowering in the C back end | Loops plus SIMD plus pool | D-rows show CPU baseline vs NumPy | 8 |
| P5-3 | StableHLO emission and execution through user-installed JAX/PJRT, with compile cache (D-019) | `exc run` offloads pure array functions | Results within tolerance vs the CPU reference; missing JAX → CPU with a one-line note | 13 |
| P5-4 | Placement cost model calibrated at install | `exc hw --calibrate`, `--explain-placement` | Picks the faster device in ≥90% of a 40-case size sweep | 8 |
| P5-5 | Numerics contract (D-026) | `strict` mode, explicit matmul precision, tolerance table in SPEC | Tests per dtype and device | 5 |
| P5-6 | Query comprehensions over lists and tables; anonymous record types (D-015) | `from … where … select` | Golden tests; results equal to Python reference | 8 |
| P5-7 | Supervised processes (D-022 layer 5) | `supervise` with restart strategies; values copied between processes | Crash-injection tests: the child restarts within its policy and the parent survives | 8 |
| P5-8 | WebAssembly and cross-compilation | C → wasm32-wasi via clang; `exc build --target` via `zig cc`/clang | Examples run in wasmtime and in a browser; cross-built Linux ARM64 binary runs in CI | 8 |
| P5-9 | C header import and profile-guided builds | `use c "m.h"`; `exc build --pgo` | Imports a libm/zlib header; PGO row reported | 5 |

Phase 5 total: 76 points.

### Phase 6: 0.6, quantum-ready

Gate: Q1–Q3 rows, golden OpenQASM 3 output validated by an external parser, and at least one dated real-QPU run per supported provider before any "runs on quantum hardware" sentence appears.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P6-1 | Linear `resource` types (Qubit, File, GpuBuffer) | Checker rules and error codes for copy, leak and use-after-consume | Golden error tests with fixes | 8 |
| P6-2 | `quantum fn` kernels; gate stdlib; `measure` with the `Measure` effect; bounded loops; resource estimate (qubits, two-qubit gates, depth, predicted success at the target's fidelity) | Kernel subset | Measurement inside a `qfree` block is rejected; the estimate is printed by `exc check` | 8 |
| P6-3 | OpenQASM 3 emitter | `exc build --qasm` | Golden text tests; CI parses output with an external OpenQASM 3 parser (dev-only dependency) | 5 |
| P6-4 | Statevector simulator (Python ≤16 qubits, C ≤26) with seeds, replay mode and `expect_distribution` | `run(kernel, on: simulator)` | Bell/GHZ/Grover/QFT amplitudes match exact values to 1e-12; chi-square tests pass at the declared confidence | 8 |
| P6-5 | Provider plugins through interop (Braket QASM3, IBM via qiskit, Azure via qdk); asynchronous `Job`; explicit paid-QPU confirmation | `on qpu("…")` | A billable target without confirmation is a compile error; jobs time out cleanly | 8 |
| P6-6 | Auto-uncompute (`with ancilla`), auto-adjoint and auto-controlled for `qfree` code | Features | Uncomputed ancillas verified back in \|0⟩ in the simulator | 5 |
| P6-7 | QIR Base emission and capability check | `exc build --qir`; error "kernel needs Adaptive RIF; target supports Base" | Golden tests against declared profiles | 5 |
| P6-8 | Algorithm library (Grover, QFT, phase estimation) plus GPU simulation via optional CUDA-Q/Aer | `quantum` stdlib | Q-rows for simulator correctness and real-QPU runs (vendor, date, reported fidelity) | 5 |

Phase 6 total: 52 points.

### Phase 7: 0.7, the certified profile for safety-critical and implant-class code

Gate: the demo controller builds as MISRA-oriented C under gcc `-Werror` (and CompCert where installed), two clean builds are bit-identical, the SBOM validates, and every leak test is rejected.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P7-1 | `mode certified` rules (D-021) | No heap after initialization, bounded loops and recursion, banned effects, `Fixed[q]`, physical units, range types | 60 conforming and 60 violating programs classified correctly | 13 |
| P7-2 | Information-flow labels and the consent capability | `Neural`/`Personal` labels; `Egress` effect requires `Consent` | 30 leak programs rejected, 30 compliant programs accepted | 8 |
| P7-3 | Static bounds report | Max stack depth, loop-bound products, heap = 0, as JSON | Report matches hand-computed bounds on 10 programs | 5 |
| P7-4 | Proved contracts via optional SMT (SMT-LIB2 text; z3/cvc5 if installed) | `exc prove` | All overflow, division-by-zero and bounds conditions on the demo discharged or reported with a location | 13 |
| P7-5 | MISRA-oriented C emission | `exc build --certified` | gcc `-Wall -Wextra -Werror` clean; CompCert builds where present; MISRA checker report in CI | 8 |
| P7-6 | Evidence pack | Reproducible builds, SPDX SBOM from the stdlib, `@req("…")` traceability matrix | Two clean builds bit-identical; SBOM validates against the schema | 5 |
| P7-7 | Demo: simulated closed-loop stimulator with a charge-density contract and staged commit for decoded intents | `examples/certified/` plus a "not a medical device" notice | Contract violations caught in simulation; no irreversible effect without confirmation | 5 |
| P7-8 | Qualification roadmap | Document covering the IEC 62304 Class C path, the Ferrocene precedent, cost and partner needs; Murat's go/no-go recorded at 1.0 | Decision entry exists | 2 |

Phase 7 total: 59 points.

### Phase 8: 0.8, human interface and evidence (runs from 0.4, lands in 0.8)

Gate: skins round-trip losslessly, the H3 preregistered RCT is complete, and any "friendlier" claim quotes it.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P8-1 | Spoken-name table, `exc speak`, explicit-end skin | Skins over the canonical tree | Round trip is byte-identical on the whole corpus | 5 |
| P8-2 | Localized keyword skins: Spanish, Turkish (SOV order), Hindi (non-Latin script) | Skin files and grammar tests | Round trip on the corpus; a native-speaker review of each skin | 8 |
| P8-3 | Translated error catalogs in the same languages | `messages/{es,tr,hi}.toml` | vocab_ok holds per language; every code is covered | 5 |
| P8-4 | Unicode identifiers with bidi and confusable lint | Lint rules | Trojan-Source-style samples rejected | 3 |
| P8-5 | Constrained-input front end: grammar-constrained voice or LLM input → canonical code, interpretation shown, confirm before commit | `exc intent` demo | No edit is applied without confirmation; decoder output always parses | 8 |
| P8-6 | Think-aloud rounds (PLIERS), 3 rounds × 5–15 participants | Findings turned into board stories | Each round produces a report and stories | 8 |
| P8-7 | Playground opt-in telemetry and A/B tests of message variants | Consent screen; time-to-fix and repeated-error metrics | H2 row with a preregistered metric | 8 |
| P8-8 | Preregistered RCT: Excession vs Python vs a Randomo placebo, with Token Accuracy Maps | Protocol, data, analysis; n from power analysis (≈63 per group) | H3 row; any "friendlier" claim cites it | 13 |

Phase 8 total: 58 points.

### Phase 9: 1.0 stability, and 1.x

Gate: a written compatibility promise, the conformance suite published, the L3 decision recorded, and the governance review done.

| ID | Task | Deliverable | Acceptance test / metric | Size |
|---|---|---|---|---|
| P9-1 | Compatibility promise plus edition 2027 frozen; named behaviour switches kept ≥2 years; `exc fix --edition` (D-037) | COMPATIBILITY.md | Old-edition corpus compiles unchanged | 5 |
| P9-2 | Conformance suite as a standalone artifact; written core semantics | `conformance/` | Both back ends pass; an independent re-implementation of one module passes | 8 |
| P9-3 | Front-end performance decision (D-023) | Measured L3 rows; self-host port only if the switch rule fires | Decision entry with data | 13 (if triggered) |
| P9-4 | Governance review | Steering or foundation decision against the D-029 triggers; published finances if sponsored | Decision entry | 2 |
| P9-5 | 1.0 launch | Announcement with the scorecard, limitations and roadmap for 1.x | All phase gates green | 2 |
| 1.x | Scheduled (not dropped) | Distributed processes, STM `atomic` over `Shared` cells, hot reload, Datalog rules, restricted macros, compile-time evaluation, reflection, reverse-mode autodiff, IREE route, NPUs, QIR Adaptive loops, VQE/QAOA, C++ interop, embedding API, JIT only if rows show a need | Each enters through D-035 | — |

Phase 9 total (excluding 1.x): 17 points, or 30 if P9-3 fires.

### Where all 14 VISION goals and all 123 FEATURES rows land

| VISION goal | Lands in (restricted form → full form) |
|---|---|
| 1 Learnability | 0.1 dial and vocab-limited errors → 0.8 skins and RCT evidence |
| 2 Readability / English-like | 0.2 phrase calls and trailing `if` |
| 3 Writing speed / AI assistant | 0.1 inference → 0.4 MCP, `exc fix`, corpus |
| 4 Errors | 0.1 → 0.2 catalog → 0.8 translations |
| 5 Safety | 0.1 no null in practice, checked Int → 0.2 effects and contracts → 0.7 proved |
| 6 Run speed | 0.3 C back end and rows → 0.5 arrays and PGO; JIT 1.x if measured need |
| 7 Build speed | 0.2 incremental queries → 0.3 content-addressed cache |
| 8 Portability | 0.1 OS/CPU installers → 0.5 wasm and cross builds; phones 1.x |
| 9 Interop | 0.1 Python → 0.3 C → 0.4 wheels → 0.5 headers → 1.x C++ |
| 10 Installs everywhere | 0.1 (step 1b) → 0.4 signed |
| 11 Uses all hardware | 0.1 detect plus pure `par` → 0.3 SIMD and threads → 0.5 GPU/TPU → 1.x NPUs |
| 12 Quantum-ready | 0.6 → 1.x Adaptive |
| 13 Best human interface / implants | 0.2 locality and errors → 0.7 certified → 0.8 skins and constrained input |
| 14 Concurrency and parallelism | 0.1 `par` → 0.2 structured tasks and channels → 0.3 native → 0.5 supervision → 1.x distributed |

| Release | FEATURES.md rows placed there (restricted forms in brackets) |
|---|---|
| 0.1 | 1, 5 (interpolation), 9 (ranges), 13 [levels change errors and allowed features], 14, 15, 16 [`Any` only at the Python border], 17 (records), 30 (checked Int), 31, 51 [inherent on the Python back end; superseded natively by 52/54], 54 (semantics), 68 [processes, pure only], 75, 83, 84 (JSON) |
| 0.2 | 2, 3, 4 [`if`/`match` expressions], 5 (raw/multiline), 6, 8, 9 (slicing), 10, 11, 17 (variants), 18, 19, 23, 25, 26 (runtime), 29, 30 (decimals), 32, 33, 36, 40 [`Result` + `?`, no exceptions], 41 (`with`), 50 [phrase calls], 63, 65, 67 [structured tasks, no async colouring], 85, 89, 91, 99, 101 [seeded `Random`] |
| 0.3 | 37, 39 [generators plus tasks], 52, 53 [inferred moves + `inout`, no lifetimes], 54 (COW), 55, 57, 58 [`extern` in `unsafe`], 60 [Python dev tier + C AOT], 62 [self tail calls], 64, 69 (auto-vectorized), 73, 92, 97 [build cache], 98 (aim) |
| 0.4 | 7 [UFCS chaining, fmt picks], 14 (doctests), 20, 21 [static overloading + coherence], 24 [runtime-checked], 34 [methods on records, no inheritance], 35 [trait defaults], 36 (visibility), 45 [standard numeric traits only], 78 (playground), 84 (`exc fix`), 87 [optional kernel package], 88, 90, 93 [source-mapped debugger], 94, 95, 96 (field), 100, 106 (begins) |
| 0.5 | 22 [anonymous records for queries], 38 [lazy iterators], 46, 48, 49 (tensors), 59, 61, 66, 69 (`Vec[T,n]`), 70 [pure array functions], 76 (headers), 77 [superseded for JS/BEAM/JVM by 78], 78 (native wasm), 82 |
| 0.6 | 28, 81, 107–110, 111 [`if` on results], 112, 113 [`qfree` only], 114, 115, 116, 117, 118, 119, 120, 123 [Grover, QFT, phase estimation] |
| 0.7 | 24 (proved), 26 (proved), 56 [static allocation], 74, 79, 98 (verified), 102, 103 [CompCert path], 104 |
| 0.8 | 12, 105, 106 (gate), 49 [autodiff for pure array functions via JAX] |
| 1.0 | 96 (promise) |
| 1.x | 27 [SMT ghost code], 42 [hygienic, declared], 43, 44 [read-only], 47 [Datalog], 71 [`atomic` on `Shared`], 72, 80, 86, 111 (loops), 121, 122, 123 (VQE/QAOA) |

The plan totals about **515 points before 1.x**. For calibration, the history in these notes says independent languages took 5–9 years to reach 1.0, and the AI team compresses implementation, not evidence. The rows that cannot be compressed are those that need humans or external hardware: think-aloud rounds, the RCT, real-QPU runs, signed binaries and multi-vendor GPU access. They should be scheduled first in calendar time even though they land late in version order.

## Conclusion

The research changes the shape of Murat's ambition rather than its size. Every hard vision goal (GPUs and TPUs, qubits, implants, learners, AI agents) turns out to need the same two mechanisms: a fixed, inferred effect system and value semantics. Each goal is then delivered as a *subtraction* from one core: a pure array kernel, a linear quantum kernel, a certified subset, a level-limited dialect. That is the difference between PL/I and Ada/SPARK, and it is why one language can honestly hold all 14 goals without becoming a second-system failure. Two decisions are urgent, and the current documents miss both. Value semantics must be fixed before the Python back end makes reference aliasing observable. The lossless, query-based front end must replace the 0.1 parser before 0.2 features accumulate on top of it.

The second insight concerns credibility. For an AI-built language in 2026, the scarce resource is not code. It is external verification and human evidence: the CPython, C-compiler, Qiskit and NumPy oracles, the clean-machine quick start, and the preregistered studies. The plan therefore treats tests that anyone can run and scorecard rows with dates as the product's real launch features. Its claims test means Excession never says "fastest" or "friendliest" until a measured row says so, and by its own rules that is the only kind of claim it may make.

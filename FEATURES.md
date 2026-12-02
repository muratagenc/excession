# Feature catalog — what 70 years of languages offer (Murat, 2026-12-02)

Murat: "we need a wider list gathered from other old languages" — so nothing is forgotten. Every row must be placed
by the team (plan-1) in ROADMAP.md: **adopt** (release), **adopt in a restricted form** (release + limits), or
**later** (release). Under the Decision mandate nothing is dropped; a row may only be marked *superseded* if another
row delivers the same benefit better (say which). Origins are the best-known sources, not always the first.

Status column (filled by the team): `0.1` / `0.2` / … / `later` / `superseded by #N`.

## 1. Syntax and readability
| # | feature | from | status |
|---|---|---|---|
| 1 | Indentation-based blocks | ISWIM, ABC, Python, Haskell | |
| 2 | Keyword-light, readable syntax; one canonical form + formatter | ABC, Python, Go (gofmt) | |
| 3 | English-like statements (restricted, unambiguous) | COBOL, HyperTalk, AppleScript, Inform 7 | |
| 4 | Expression-oriented (if/blocks return values) | Lisp, ML, Rust, Ruby | |
| 5 | String interpolation and raw/multiline strings | Perl, Ruby, Python f-strings | |
| 6 | Named and default arguments | Smalltalk keywords, Ada, Python | |
| 7 | Pipelines / method chaining (`x |> f |> g`) | Unix shell, F#, Elixir | |
| 8 | Comprehensions | SETL, Haskell, Python | |
| 9 | Ranges and slicing | Pascal, APL, Python | |
| 10 | Pattern matching and destructuring | ML, Prolog, Erlang, Rust | |
| 11 | Literals for money, units, %, dates, durations | COBOL PICTURE, F# units of measure | |
| 12 | Localized / multilingual keywords for learners | Hedy, Scratch, Citrine | |
| 13 | Gradual syntax levels for learners | Hedy, Racket teaching languages | |
| 14 | Literate programming / executable docs | Knuth WEB, Jupyter, Rust doctests | |

## 2. Types and correctness
| # | feature | from | status |
|---|---|---|---|
| 15 | Static types with inference | ML, Haskell, OCaml, Rust | |
| 16 | Gradual typing / dynamic escape hatch | Common Lisp, TypeScript, Python hints | |
| 17 | Algebraic data types (records + variants) | Hope, ML, Haskell, Rust enums | |
| 18 | No null; Option/Maybe | ML, Haskell, Rust, Swift | |
| 19 | Generics / parametric polymorphism | CLU, ML, Ada, Java, Go | |
| 20 | Interfaces / traits / type classes | Haskell type classes, Rust traits, Go interfaces | |
| 21 | Multiple dispatch | CLOS, Dylan, Julia | |
| 22 | Structural typing | OCaml objects, TypeScript, Go interfaces | |
| 23 | Flow-sensitive narrowing | TypeScript, Kotlin smart casts | |
| 24 | Refinement / range types (`1..100`) | Pascal subranges, Ada, Liquid Haskell | |
| 25 | Units of measure in types | F#, Fortress | |
| 26 | Design by contract (pre/post/invariants) | Eiffel, Ada/SPARK, Dafny | |
| 27 | Dependent types / proofs (optional) | Coq, Agda, Idris, Lean | |
| 28 | Linear / affine types (use-once resources) | Clean, Rust, Linear Haskell, quantum PLs | |
| 29 | Effect tracking (IO, network, money, AI, random) | Koka, Eff, Unison abilities, Haskell IO | |
| 30 | Checked integer overflow, exact decimals | Ada, Swift, COBOL decimal | |
| 31 | Immutability by default | ML, Clojure, Rust | |

## 3. Abstraction and program structure
| # | feature | from | status |
|---|---|---|---|
| 32 | First-class functions, closures | Lisp, Scheme, ML | |
| 33 | Higher-order functions (map/filter/reduce) | Lisp, APL, ML | |
| 34 | Objects and classes (optional) | Simula, Smalltalk, C++, Java | |
| 35 | Composition over inheritance; mixins | Self, Ruby, Go embedding | |
| 36 | Modules and namespaces with visibility | Modula-2, Ada packages, ML modules | |
| 37 | Iterators and generators | CLU, Icon, Python | |
| 38 | Lazy evaluation (opt-in) | Haskell, Scheme streams | |
| 39 | Coroutines | Simula, Modula-2, Lua | |
| 40 | Exceptions vs result values; `?` propagation | PL/I, Ada, Java; Rust `Result` | |
| 41 | Resource safety (`with`, RAII, `defer`) | C++ RAII, Python `with`, Go `defer` | |
| 42 | Macros / metaprogramming (hygienic) | Lisp, Scheme, Rust | |
| 43 | Compile-time execution | Lisp, D CTFE, Zig comptime | |
| 44 | Reflection / introspection | Smalltalk, Java, Python | |
| 45 | Operator overloading (restricted) | ALGOL 68, C++, Python | |
| 46 | Declarative queries in the language | SQL, LINQ, Datalog | |
| 47 | Logic rules / unification (restricted) | Prolog, Datalog, miniKanren | |
| 48 | Array programming / whole-array ops | APL, Fortran 90, NumPy, Julia | |
| 49 | Tensors with automatic differentiation | JAX, Swift for TensorFlow, Julia Zygote | |
| 50 | DSL embedding (internal DSLs) | Lisp, Ruby, Kotlin builders | |

## 4. Memory and performance
| # | feature | from | status |
|---|---|---|---|
| 51 | Garbage collection (option) | Lisp, Java, Go | |
| 52 | Reference counting with reuse (Perceus) | Swift ARC, Koka, Lean 4 | |
| 53 | Ownership and borrowing | Cyclone, Rust | |
| 54 | Mutable value semantics / copy-on-write | Swift, Hylo | |
| 55 | Arenas / regions | ML Kit, Cyclone, Zig allocators | |
| 56 | Explicit allocators, no hidden allocation | Zig, C | |
| 57 | Zero-cost abstractions, monomorphization | C++, Rust | |
| 58 | Inline assembly / intrinsics (unsafe) | C, C++, Rust | |
| 59 | Control of data layout (structs-of-arrays) | C, Jai, Zig | |
| 60 | Tiered execution: interpreter → JIT → AOT | Smalltalk, Self, Java HotSpot, Julia | |
| 61 | Profile-guided optimization | GCC/LLVM PGO, HotSpot | |
| 62 | Tail calls | Scheme, ML | |

## 5. Concurrency, parallelism, distribution
| # | feature | from | status |
|---|---|---|---|
| 63 | Threads with race-free guarantees | Rust Send/Sync, Ada tasks | |
| 64 | Lightweight tasks / green threads | Erlang, Go goroutines, Java virtual threads | |
| 65 | Channels / CSP | Occam, Go, Clojure core.async | |
| 66 | Actors and supervision trees ("let it crash") | Erlang/OTP, Akka, Pony | |
| 67 | async/await and structured concurrency | C#, Python, Kotlin, Swift, Trio | |
| 68 | Parallel loops, map/reduce, work-stealing | Cilk, OpenMP, Rayon, Chapel `forall` | |
| 69 | SIMD / vector types | Fortran vectorization, C intrinsics, Mojo SIMD | |
| 70 | GPU/TPU kernels from high-level code | CUDA, Triton, JAX/XLA, Julia CUDA.jl, Mojo | |
| 71 | Software transactional memory | Haskell STM, Clojure refs | |
| 72 | Distributed processes, location transparency | Erlang, Chapel locales, Unison | |
| 73 | Deterministic parallelism | Haskell par, deterministic reductions | |
| 74 | Real-time / bounded-time code | Ada Ravenscar, SPARK | |

## 6. Interop and platforms
| # | feature | from | status |
|---|---|---|---|
| 75 | Call Python libraries | Mojo, Julia PyCall, PyO3 | |
| 76 | Call C (and C++) directly | Zig `@cImport`, Swift, Nim | |
| 77 | Run on existing platforms (JVM, BEAM, JS) | Kotlin, Elixir, Gleam, TypeScript | |
| 78 | WebAssembly / browser target | Rust, Go, Zig | |
| 79 | Embedded / microcontrollers | C, Ada, Rust embedded, MicroPython | |
| 80 | Embeddable as a scripting language | Lua, Tcl | |
| 81 | Quantum kernels (OpenQASM 3 / QIR) | Q#, Qiskit, Guppy, CUDA-Q | |
| 82 | Cross-compilation to every OS/CPU | Go, Zig | |

## 7. Tooling and developer experience
| # | feature | from | status |
|---|---|---|---|
| 83 | Friendly error messages with fixes, `explain` | Elm, Rust | |
| 84 | Machine-readable errors + safe auto-fix | rustc JSON + `cargo fix` | |
| 85 | REPL and live programming | Lisp, Smalltalk, Python | |
| 86 | Hot code reloading | Erlang, Smalltalk | |
| 87 | Notebooks | Mathematica, Jupyter | |
| 88 | Language server (editor support) | rust-analyzer, gleam | |
| 89 | Formatter | gofmt, rustfmt, black | |
| 90 | Package manager + lockfile + registry | CPAN, npm, cargo, uv | |
| 91 | Built-in test runner, doctests, property tests | Rust, Python, QuickCheck (Haskell) | |
| 92 | Benchmark harness | Go testing.B, criterion | |
| 93 | Debugger and time-travel debugging | gdb, rr, Elm time travel | |
| 94 | Online playground | Go, Rust, Gleam playgrounds | |
| 95 | Documentation generator | javadoc, rustdoc | |
| 96 | Editions / compatibility promise + migration tool | Rust editions, Go 1 promise, `go fix` | |
| 97 | Content-addressed code, no dependency hell | Unison | |
| 98 | Reproducible builds | Nix, Bazel, Go | |

## 8. AI-native, safety-critical, human interface
| # | feature | from | status |
|---|---|---|---|
| 99 | AI calls as a typed, logged, failure-aware effect | new (Excession) | |
| 100 | Docs and tools for AI agents (llms.txt, MCP server) | Go gopls MCP, 2025 practice | |
| 101 | Probabilistic values and testing | Church, Stan, quantum PLs | |
| 102 | Safety-critical subset (no GC pauses, bounded memory) | Ada Ravenscar, MISRA C, SPARK | |
| 103 | Qualified / verified compiler path | CompCert, Ferrocene | |
| 104 | Data-flow / privacy labels (data leaving a device) | Jif, information-flow types | |
| 105 | Accessibility: voice-codable, screen-reader friendly | Talon practice, Quorum | |
| 106 | Evidence-based syntax design (user studies) | Quorum | |

## 9. Quantum computing
| # | feature | from | status |
|---|---|---|---|
| 107 | Qubit type with no-cloning enforced (linear/affine qubits) | Guppy `@owned`, Silq, QWIRE | |
| 108 | Quantum kernels inside a classical program (host/kernel split) | Q# operations, CUDA-Q `@kernel`, Catalyst `@qjit`, Guppy | |
| 109 | Gates and circuits as first-class values; circuit builders | Qiskit, Cirq, Quipper | |
| 110 | Measurement as an effect (consumes the qubit, yields a classical bit) | Guppy, Q#, OpenQASM 3 | |
| 111 | Mid-circuit measurement and classical feedback (real-time control flow) | OpenQASM 3, QIR Adaptive profile | |
| 112 | Automatic uncomputation of temporary qubits | Silq, Qrisp, Q# `within…apply` | |
| 113 | Reversible functions; adjoint (inverse) and controlled versions generated automatically | Q# `Adj + Ctl`, Quipper, Silq | |
| 114 | Compile-time resource estimation (qubits, gates, depth, T-count) | Azure resource estimator, Quipper | |
| 115 | Hardware capability profiles checked at compile time | QIR Base/Adaptive profiles | |
| 116 | Output standard formats: OpenQASM 3 and QIR | OpenQASM 3 (Cross et al. 2022), QIR Alliance | |
| 117 | Simulators: CPU and GPU statevector, seeded and replayable for tests | Qiskit Aer, cuQuantum, Quantinuum Selene | |
| 118 | Run on cloud quantum hardware (IBM, Azure, Braket, Quantinuum) — opt-in, never by default | Qiskit Runtime, Azure Quantum, Amazon Braket | |
| 119 | QPU as one more device beside CPU/GPU/TPU (async jobs, capabilities descriptor) | CUDA-Q targets, PJRT-style devices | |
| 120 | Statistical testing of probabilistic results (shots, confidence bounds) | Qiskit testing practice, property testing | |
| 121 | Differentiable quantum programs (variational / hybrid optimization) | PennyLane, Catalyst | |
| 122 | Error-correction and logical-qubit awareness (future hardware) | Guppy/HUGR, Q# roadmap, IBM Starling plans | |
| 123 | Quantum algorithm library (Grover, QFT, phase estimation, VQE, QAOA) | Qiskit, Q# libraries | |

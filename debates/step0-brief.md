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

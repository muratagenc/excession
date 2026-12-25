# Excession examples

Run any of them with `exc FILE.exc` (for example `exc examples/hello.exc`). Every example has a `.expected.txt`
(first line `exit: N`, then the exact output) and `tests/test_examples.py` runs all of them on every test run:
on the bootstrap path, the normal way, and compiled natively at `-O0`, `-O2` and `-O3` where the native back end
supports the program. All runs must print the same bytes.

| File | What it shows | Native |
|---|---|---|
| hello.exc | `let`, string interpolation, `print` | yes |
| fizzbuzz.exc | inclusive ranges `1..15`, `mod`, `if` / `else if` | yes |
| records_lists.exc | records, `List[Item]`, `for` over a list, value semantics (a copy never changes the original) | yes |
| recursion.exc | functions with typed parameters, recursion (factorial, Fibonacci, gcd, Ackermann), checked 64-bit Int | yes |
| strings.exc | `length`, `upper`, `lower`, `contains`, `split`, building text in a loop | bootstrap path (`split` not native yet) |
| sorting.exc | insertion sort and binary search with `while`, `and`, index updates, `div` | yes |
| spectral.exc | a numeric kernel compiled to SIMD code: each row is one vector lane, same bits as C (D-063) | yes |
| epidemic.exc | a small simulation (SIR model) with Float state in a record and `math.floor` | yes |
| runtime_error.exc | a runtime error (list index past the end) stops with the source line, never garbage | yes (stops with exit 1) |
| money.exc | exact money and unit safety: `$500.00 + 3 shares` is a compile error (E040) | no (compile error) |
| trading_rule.exc | an English-like rule with `Money[USD]`, `% of`, units and a trailing `if` | bootstrap path |
| interop.exc | `use python "math"` interop | yes (`math` compiles to C libm) |
| typo.exc | "did you mean" help for a misspelled name | no (compile error) |

"Bootstrap path" means the program runs on the temporary Python-hosted compiler for now (shown by `exc -v`); it is
removed feature by feature (target: none left at 0.3).

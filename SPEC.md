# Excession 0.x language spec (Step 0, 2026-12-02)

Status: **design document, nothing implemented yet.** Each rule names the release that implements it.
Decision numbers (D-NNN) point to `decisions.md`. Items marked **OPEN** have not been decided and must not be
promised in docs or marketing.

Executable-doc contract (D-016): every example is a ```` ```excession ```` block followed directly by an
```` ```expect ```` block. The first line of the expect block is `since: 0.N`. After that come either `out:` lines
(the exact stdout) or one `error: CODE` line followed by `mention:` lines (words the message must contain).
From 0.1 on, these pairs are golden tests. `tests/test_docs.py` already checks their shape.

---

## 1. Design principles

1. **One canonical form per construct.** No synonyms. `exc fmt` rewrites code into the canonical form (D-002).
2. **The spec owns the semantics, not the backend.** Python (0.1) and C (0.3) must give the same results on every
   golden test (D-007).
3. **Errors only use words the learner has already met at their dial level** (Marceau et al. 2011). Every error
   has a code, a location and at least one concrete fix (D-012).
4. **Friendliness and speed are hypotheses** until SCORECARD.md has a number for them (D-001, D-014).

## 2. Where Excession deliberately does NOT copy Python (D-003..D-006)

| Python | Excession | Why |
|---|---|---|
| `x = 1` creates a name | `let x = 1` (fixed) / `var x = 1` (can change); a bare `x = 1` requires an existing `var` | A typo can no longer silently create a new variable |
| truthiness (`if items:`) | conditions must be `Bool` (`if items.is_empty()`) | Empty-list, 0 and "" bugs become errors |
| `:` at the end of a block header | no colon; indentation alone opens the block; tabs are an error | Removes one syntax error class (hypothesis: should be measured with seeded error S-01) |
| `%` = modulo, `//` = floor division | `mod`, `div`; `%` is only the percent suffix (`5%`) | `5% of $x` and `a % b` cannot both exist without ambiguity |
| big ints with no limit | `Int` = 64-bit, overflow is error E030 | The 0.3 C backend must not change results |
| `round()` = banker's rounding, silent | money rounding is always explicit and named | Hidden rounding loses money |
| `None` | no null. In 0.1 a failed lookup stops with an error; `Option` + `match` arrive in 0.2 | VISION safety goal |
| `print("x")` | `print "x"` is allowed as a *statement-level command call* (rule below) | VISION learnability goal, with a narrow rule so the grammar stays unambiguous |

**Command-call rule (D-003).** A statement of the form `IDENT expr {, expr}` is a call only when the token after
`IDENT` cannot continue a binary expression. That token must be a literal, identifier, `[`, `$`, `not` or `(`.
So `print -x` parses as `print - x` and gives E013 ("write `print(-x)`"). Command calls only exist at the start
of a statement. Inside expressions, parentheses are required.

**VISION's example line in Excession.** `buy 3 shares of SPY if price < average(200 days)` is *not* valid Excession.
Free English word order is the AppleScript/COBOL trap: there is more than one way to parse it. The canonical
form is:

```
if price < average(closes, 200 days)
    buy SPY, 3 shares
```

## 3. Types, the dial, and memory

| Level | Name | What the programmer sees | Release |
|---|---|---|---|
| 0 | plain | No annotations. Types are **inferred statically** (Hindley–Milner style, local and per function). There is no dynamic duck-typing level. | 0.1 |
| 1 | typed | `mode typed` at the top of a file. Public functions need annotations. Generics. | 0.2 |
| 2 | owned | `mode owned`. Deterministic memory, no GC pauses | **OPEN** (D-010) |
| 3 | unsafe | `unsafe` blocks: raw pointers, C ABI | 0.3+ |

- Values that come from Python interop have type `Any`. An `Any` is checked when first used as a concrete type
  (first-order "transient" check). The check costs time and is measured on its own (scorecard task L2). This
  sidesteps the deep-wrapper slowdowns reported for sound gradual typing (Takikawa et al. 2016), but that paper is
  evidence about Typed Racket, not a theorem (D-009).
- The memory model for level 2 is **OPEN**. Candidates: value semantics + Perceus RC (Reinking et al. 2021);
  copy at the level boundary; ownership + borrowing. RC does not by itself give bounded pauses (cascading frees,
  cycles). The decision needs the deep-drop p99.9 measurement (scorecard task L4).
- Base types: `Int` (i64, checked), `Float` (IEEE-754 binary64), `Bool`, `Str` (UTF-8, immutable), `List[T]`,
  records. In 0.2: `Money[CUR]`, `Qty[unit]`, `Ratio`, `Duration`, `Date`, `Option[T]`, variants.
- Numbers: `7 / 2` → `3.5` (Float). `7 div 2` → `3` (floor). `7 mod 2` → `1` (sign of the divisor).
  No implicit Int↔Float conversion except `Int / Int`.

## 4. Effects (0.2; keywords reserved in 0.1, D-011)

```
fn price_of(sym: Str) -> Money[USD] uses Network
```
Effects: `Network, Disk, Broker, AI, Random, Clock, Unknown`. At level 0 they are inferred; at level 1 public
functions must list them. Every Python interop call has effect `Unknown`. The Python backend cannot enforce
effects at run time, so the guarantee is purely static and holds only for code that does not use `Unknown`.
Reserved in 0.1 (use is error E001): `uses effect owned unsafe ensures requires mode match type`.

## 5. Money and units (0.2; semantics fixed now, D-008)

- `Money[CUR]` = exact decimal amount + currency. The literal `$19.99` is `Money[USD]`. Arithmetic uses a 34-digit
  decimal context (IEEE decimal128). Values may carry more digits than the currency's scale until they are
  **settled**.
- `settle(x, half_even | half_up | down)` rounds to the currency scale (USD: 2). `print` and string conversion
  show a half-even settled value but do not change the stored value. Equality is exact on the stored value.

| Expression | Result |
|---|---|
| `Money[A] ± Money[A]` | `Money[A]` |
| `Money[A] ± Money[B]` | error E041 (fix: `convert x to B at rate`) |
| `Money * Int/Float/Ratio` | `Money` (unsettled) |
| `Money / Money[same]` | `Ratio` |
| `Money / Qty[u]` | `Money per u` (a price) |
| `(Money per u) * Qty[u]` | `Money` |
| `Money / Int` | error E042 (fixes: `split x into n`, or `settle(x / n as ratio, half_even)`) |
| `Money ± Qty`, `Money ± Int` | error E040 |
| `p% of x` | `x * p/100`, same type as `x` |
| `convert x to EUR at r` | `r` must be a `Rate[USD→EUR]` with a date; there is never an implicit FX rate |

**`split x into n`** (largest remainder; requires `n: Int > 0`; `x` must be settled). Results have the sign of `x`.
The remainder units go to the *first* parts, in order, which makes the output deterministic. Invariants:
`sum == x`, and `max - min ≤ one minor unit`. Checked 2026-12-02 by a Python prototype: 0 violations in 100 000
random cases (n 1..97, |x| ≤ $100 000).

Verified Python facts behind this design (run 2026-12-02, CPython 3.12): `0.1 + 0.2 == 0.3` → `False`;
`Decimal(1)/Decimal(3)*3` → `0.9999999999999999999999999999`; `round(2.5)` → `2`;
`Decimal('0.125')` rounded to cents is `0.13` with half_up and `0.12` with half_even.

## 6. Interop (D-013)

- 0.1: `use python "math"` makes Python module names available. Results are `Any`, with effect `Unknown`.
- 0.3: `use c "m.h"` inside `unsafe`, or through a typed `extern fn` declaration.
- **Source maps are required in 0.1.** Every runtime error shows `.exc` lines, never generated Python.

## 7. Error-message style (D-012)

```
error E012: `total` is used before it was made        (sum.exc, line 2)
  2 | total = total + 5
      ^^^^^
  To make a new name, write `var` (it can change) or `let` (it stays fixed).
  fix:  var total = 5
```
Rules: a stable code (`exc explain E012`), file:line and a caret, one sentence saying what went wrong, then a
fix written as code. The fix can be applied mechanically, and the result must compile (scorecard check
`fix_compiles`). Level-0 messages may not use the words on the level-1+ vocabulary list (`type`, `annotation`,
`generic`, `borrow`, `lifetime`, `effect`, `pointer`). An AI-suggested fix (sharedlib/claude_cli, opt-in) is
always shown as a diff, labelled as AI, logged, and **never applied silently**.

## 8. Grammar of the 0.1 subset (EBNF sketch)

```
program    = { stmt NEWLINE } ;
stmt       = let | var | assign | fn | record | if | while | for | return | use | cmdcall | expr ;
let        = "let" IDENT [ ":" type ] "=" expr ;
var        = "var" IDENT [ ":" type ] "=" expr ;
assign     = place "=" expr ;                      (* place must be a var / var field / var[i] *)
fn         = "fn" IDENT "(" [ param { "," param } ] ")" [ "->" type ] block ;
param      = IDENT [ ":" type ] ;
if         = "if" expr block { "else" "if" expr block } [ "else" block ] ;
while      = "while" expr block ;
for        = "for" IDENT "in" expr block ;
return     = "return" [ expr ] ;
use        = "use" "python" STRING [ "as" IDENT ] ;
record     = "record" IDENT block_of_fields ;          (* fields: IDENT ":" type *)
cmdcall    = IDENT arg0 { "," expr } ;             (* arg0 starts with a non-operator token, see D-003 *)
block      = NEWLINE INDENT stmt { NEWLINE stmt } DEDENT ;   (* 4 spaces; tab = error E002 *)
expr       = or ;
or         = and { "or" and } ;     and = not { "and" not } ;     not = "not" not | cmp ;
cmp        = range [ ("=="|"!="|"<"|"<="|">"|">=") range ] ;     (* non-associative: a<b<c = E014 *)
range      = sum [ (".." | "..<") sum ] ;
sum        = term { ("+"|"-") term } ;
term       = unary { ("*"|"/"|"div"|"mod") unary } ;
unary      = "-" unary | postfix ;
postfix    = atom { "(" [ expr { "," expr } ] ")" | "[" expr "]" | "." IDENT } ;
atom       = INT | FLOAT | STRING | "true" | "false" | IDENT | "[" [ expr { "," expr } ] "]" | "(" expr ")" ;
type       = IDENT [ "[" type { "," type } "]" ] ;
STRING     = '"' { char | "{" expr "}" } '"' ;     (* interpolation *)
COMMENT    = "#" ... end of line ;
```
Not in 0.1: `$`/units/`%` literals, `match`, `Option`, effects, contracts, levels ≥ 1, classes, exceptions,
operator overloading, macros, user-defined generics.

## 9. Examples

```excession
print "hello"
```
```expect
since: 0.1
out: hello
```

```excession
var total = 0
for i in 1..10
    total = total + i
print total
```
```expect
since: 0.1
out: 55
```

```excession
fn area(w, h)
    return w * h
print area(3, 4)
```
```expect
since: 0.1
out: 12
```

```excession
let names = ["Ada", "Linus", "Grace"]
for n in names
    if n.length() > 4
        print "{n} has a long name"
```
```expect
since: 0.1
out: Linus has a long name
out: Grace has a long name
```

```excession
record Point
    x: Float
    y: Float
let p = Point(x: 3.0, y: 4.0)
print (p.x * p.x + p.y * p.y)
```
```expect
since: 0.1
out: 25.0
```

```excession
print 7 / 2
print 7 div 2
print 7 mod 2
```
```expect
since: 0.1
out: 3.5
out: 3
out: 1
```

```excession
use python "math"
print math.sqrt(2.0)
```
```expect
since: 0.1
out: 1.4142135623730951
```

```excession
total = 5
```
```expect
since: 0.1
error: E012
mention: var
mention: let
```

```excession
let items = []
if items
    print "has items"
```
```expect
since: 0.1
error: E020
mention: is_empty
```

```excession
var x = 9223372036854775807
x = x + 1
```
```expect
since: 0.1
error: E030
mention: too big
```

```excession
let x = 4
print -x
```
```expect
since: 0.1
error: E013
mention: print(-x)
```

```excession
let price = $19.99
print price * 3
print 5% of $200
print split $1.00 into 3
```
```expect
since: 0.2
out: $59.97
out: $10.00
out: [$0.34, $0.33, $0.33]
```

```excession
let cash = $500
let held = 3 shares
print cash + held
```
```expect
since: 0.2
error: E040
mention: dollars
mention: shares
```

```excession
let cost = $90.00
let n = 3 shares
let each = cost / n
print each
print each * 2 shares
```
```expect
since: 0.2
out: $30.00 per share
out: $60.00
```

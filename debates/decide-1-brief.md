DECISION ROUND (Jess's order — read the "Decision mandate" in .debating.md first).

Jess: "force the team to make a decision, no rejection, outcome is the most important goal".

Decide these four, now, each with Status: decided. Then the leader updates decisions.md, SPEC.md and SCORECARD.md.
Nothing may remain marked OPEN, pending or needs-Jess anywhere in the docs.

1. D-002 English-like code. VISION item 2 wants `buy 3 shares of SPY if price < average(200 days)` to read like
   that. Do not reject it. Decide the exact design that allows English-like word order without ambiguity
   (e.g. a fixed set of grammar forms such as trailing `if` / `unless`, `of`, unit phrases, still one canonical form
   that `exc fmt` produces). Give the grammar rule and 3 examples with expected output/errors.
2. D-010 memory model for the "owned" level. Pick one now (default + the L4 measurement and threshold that would
   make us switch, and to what).
3. D-015 the "traps". Multiple dispatch (Julia) and declarative queries/rules (SQL/Prolog) are VISION goals: decide
   HOW and WHEN each enters (restricted form, release number, library vs syntax), with the constraints that keep
   errors local and compilation fast. Keep the other bans only if they don't remove a VISION goal.
4. D-017 dependencies. Decided by Jess's lead (record it): Excession is a PUBLIC product, so anyone who clones the
   GitHub repo must be able to run it with only Python 3.10+. The toolchain uses the standard library only; no
   sharedlib, claude_cli or pip packages. Remove the sharedlib imports the scaffold put in excession/__main__.py.
   House rule 2 still applies the other way: generic algorithms we write here (e.g. money split, benchmark stats)
   get COPIED into ~/swhouse/libs/sharedlib for our other projects; Excession never imports it.

Also: sweep decisions.md and SPEC.md for any other OPEN/pending item and decide it the same way.
Keep tests passing: python3 -m unittest discover -s tests -t .

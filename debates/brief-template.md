# Debate Brief Template (D-035, D-018)

Copy this template for every new debate brief in `debates/`.

---

## Step / Goal
One-paragraph description of the scoped, single-session deliverable.

## 1. VISION item(s) served (D-035)
List the exact goal numbers in `VISION.md`.

## 2. Evidence or measured need (D-035)
Cite scorecard rows, test failures, or concrete user/engineering findings.

## 3. Proposed specification & golden tests (D-016, D-035)
Link or sketch the ```` ```excession ```` + ```` ```expect ```` pairs that define success.

## 4. Misuse error codes & fixes (D-012, D-035)
Name the error codes, required words (`must_mention`), and mechanical fixes.

## 5. Cognitive Dimensions note (D-035)
Note trade-offs in closeness of mapping, error-proneness, viscosity, and progressive disclosure.

## 6. Out of scope ("not in this release", D-035)
State explicitly what is deferred to a later release so this step stays buildable in one session.

## 7. Shared library question (Rule 2, D-018)
Answer: **Should any generic algorithm built in this step be copied into `~/swhouse/libs/sharedlib`?**
(Remember: Excession never imports from `sharedlib` — generic modules are copied outward with unit tests.)

## 8. Acceptance checks
Exact commands and test assertions that must pass before the step is done.

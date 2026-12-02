PLAN REVIEW — make a better plan for Excession (Murat's order: "with the debate team, analyze the findings, try to
provide a better plan for Excession"). Read .debating.md (Decision mandate, Authorship) first.

Input: a deep-research report built from 12 research notes —
  reports/Designing a new language from scratch.md          (the report, with a phased task plan)
  research_notes/Designing a new language from scratch/*.md (the 12 notes: language histories 1950s–2020s,
  failures, compiler architecture, CPU/GPU/TPU, quantum, developer experience, usability and benchmarking,
  human language and brain–computer interfaces, governance and launch)
plus FEATURES.md (123 features from 70 years of languages, including quantum computing), VISION.md (14 goals), SPEC.md, SCORECARD.md, decisions.md.

Debate:
1. Challenge the report's plan. Where is it wrong, too slow, too vague, or repeating a historical failure
   (overclaiming, second-system scope, no killer use case, closed process, automatic-parallelism promises)?
   Where does it under-deliver a VISION goal? Each member: the top 3 changes you'd make, with evidence from the notes.
2. Decide the strategic questions as numbered decisions (no OPEN): the first killer domain/use case; the host
   language and backend path from the Python-hosted 0.1 to native speed; how GPU/TPU/quantum/implant goals are
   staged; what "first working version" must include to be believed; launch and community steps; how the AI team's
   work is made credible (tests anyone can run, honest labels: shipped / in progress / planned).
3. Then the leader writes:
   - ROADMAP.md: phases with goals, concrete tasks, deliverables, acceptance tests/metrics, rough sizes, and the
     release each VISION goal lands in (all 14 goals placed — none dropped; concurrency/parallelism (goal 14) gets its own track: threads/tasks, async, parallel loops, SIMD, supervision, distributed);
   - FEATURES.md: fill the status column for ALL 123 rows (adopt in release N / restricted form + limits / later N /
     superseded by #M with why). Nothing dropped. Add rows for anything valuable the catalog missed (with origin);
   - decisions.md entries for every strategic choice (with one-line dissent);
   - updates to debates/step1-brief.md and debates/step1b-brief.md if the plan changes what 0.1 / the installers
     must contain (keep them buildable in one session);
   - .proj/board.json stories for the next phases (keep existing ids; add new ones with points and tags), and
     regenerate BOARD.md with `proj board excession`;
   - README.md: a short "Roadmap" section linking ROADMAP.md, with shipped / in progress / planned labels.
Keep tests passing: python3 -m unittest discover -s tests -t .

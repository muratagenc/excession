IDE-1 — EXCESSION IDE + PLUGINS FOR OTHER IDEs: DECIDE THE PLAN (Murat's order 2026-12-05: "we need to include an
Excession IDE to the project, and plugins/extensions for other IDEs"). Decision + roadmap step; build only the
foundation named in section 3.D this session.

Read .debating.md (Decision mandate, Authorship) first, then VISION.md (esp. 1 learnability, 3 writing speed/AI-native,
13 human-computer interface), ROADMAP.md Phase 4 (P4-1 `exc lsp`, P4-2 `exc mcp`, P4-10 grammars + VS Code extension),
P2-12 / P4-6 (browser playground), decisions.md. The goal is not up for rejection; decide HOW and WHEN (no OPEN).

## Step / Goal
1. An **Excession IDE**: Murat wants the language to ship with its own editor that a beginner can install and use
   right away (run, check, friendly errors, explain, fix, AI help), consistent with VISION 1, 3 and 13.
2. **Plugins/extensions for other editors**: at least VS Code (and its forks: Cursor, Windsurf, VSCodium/Open VSX),
   JetBrains IDEs (IntelliJ/PyCharm), Neovim, Emacs, Sublime Text, Zed, Helix, Vim; decide the list and the order.

## 1. VISION item(s) served (D-035)
1, 3, 13 (and 2 through highlighting/formatting of money/units and phrase calls).

## 2. Evidence or measured need (D-035)
Every successful modern language ships one language server and thin editor clients (rust-analyzer, gopls, pyright,
Kotlin, Gleam). The roadmap already plans `exc lsp` and a VS Code extension at 0.4; Murat now asks for a first-party IDE
too. Decide with evidence (cost, maintenance, reach) — do not reject the IDE; constrain it.

## 3. Decisions to make (record each as a D-number)
A. **What the Excession IDE is.** Options to weigh (pick one, or a staged path): (a) a branded distribution built on
   Code-OSS/VSCodium with the extension preinstalled; (b) Eclipse Theia; (c) a small stdlib-only desktop editor
   (Python tkinter) that runs everywhere Python runs; (d) the browser playground grown into a full web IDE (Pyodide);
   (e) a native app (e.g. Tauri). Criteria: beginner install in < 60 s, works offline, stdlib-only rule (D-017) for
   the core, maintenance cost for a tiny team, licensing (Apache-2.0 compatibility), cross-OS packaging (step 1c).
B. **One engine for all editors.** Confirm `exc lsp` (stdlib JSON-RPC) as the single brain for every client; what can
   ship before 0.4 (e.g. diagnostics + `exc explain` hover + format once `exc fmt` exists).
C. **Plugin list, order and channels**: VS Code Marketplace + Open VSX, JetBrains Marketplace (LSP API or LSP4IJ),
   Neovim (nvim-lspconfig entry + tree-sitter), Emacs (eglot + major mode), Sublime (LSP package), Zed, Helix,
   Vim. Highlighting: TextMate grammar + tree-sitter grammar (decide which is the source of truth).
D. **Build now (foundation only, stays buildable in one session):** `editors/` folder with a TextMate grammar
   (`excession.tmLanguage.json`) covering 0.1 syntax incl. `$` money, `% of`, units, trailing `if`, reserved words;
   a minimal VS Code extension (language configuration, grammar, commands "Excession: Run file" / "Check file" calling
   `exc`), and a highlighting test over every file in examples/. No LSP yet unless the team decides a tiny
   diagnostics-only `exc lsp` fits this session.
E. **Where in the roadmap**: update ROADMAP.md (new rows; renumber nothing that's shipped), board stories via `proj story`,
   and a short EDITORS.md for users (what works today, what comes when).

## 4. Misuse error codes & fixes (D-012, D-035)
Editors must show the same codes, must_mention words and fixes as `exc check --format=json` (D-025); no editor-only
messages. Quick fixes = `MachineApplicable` only.

## 5. Cognitive Dimensions note (D-035)
Progressive disclosure: the IDE opens on a "hello" file with Run and Check buttons; errors appear inline with the fix
as a one-click action; no settings needed to start.

## 6. Out of scope ("not in this release", D-035)
Debugger (DAP), refactorings beyond MachineApplicable fixes, marketplace publishing (needs Murat's accounts; list the
one-time steps in EDITORS.md like PACKAGING.md does), signing.

## 7. Shared library question (Rule 2, D-018)
Answer explicitly for any generic piece (e.g. a stdlib JSON-RPC/LSP framing helper).

## 8. Acceptance checks
- `python3 -m unittest discover -s tests -t .` passes (all existing tests + the highlighting test).
- The VS Code extension folder passes `node -e` JSON validation of package.json/grammar (no npm install needed in CI).
- decisions.md, ROADMAP.md, EDITORS.md, README (one line linking EDITORS.md) updated; authorship unchanged.

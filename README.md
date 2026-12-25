# Excession

[![tests](https://github.com/muratagenc/excession/actions/workflows/tests.yml/badge.svg)](https://github.com/muratagenc/excession/actions/workflows/tests.yml)
![version](https://img.shields.io/badge/version-0.2.1-blue)
![python](https://img.shields.io/badge/runs%20on-Python%203.10%2B-informational)
![license](https://img.shields.io/badge/license-Apache--2.0%20WITH%20LLVM--exception-green)

Created by **Murat Ahmet Genc** ([@muratagenc](https://github.com/muratagenc)) — creator, owner and lead designer.

*Excession was briefly called "gencai" (Dec 7-14, 2026); the name is Excession again (rename-4). See [RENAME.md](RENAME.md).*

**Excession is a new programming language that reads like Python, catches mistakes before your program runs, and
treats money, percentages and units as real values instead of plain numbers.** It is designed and built in the open
by a team of AI models from four companies that debate every decision, with Murat making the final call.

> **Status: 0.2.1, an early working version.** Excession is a **compiled language**: `exc hello.exc` compiles your
> program to native machine code (through C, with the C compiler already on your system) and runs it; `exc build`
> writes the executable. Features not compiled natively yet (money, units, Python modules other than `math`) still
> run on the bootstrap compiler, shown by `--verbose`. Speed is only claimed where measured on the public
> [SCORECARD](SCORECARD.md) §6b (see "What Excession can do" below).

## What Excession can do (0.2.0, in plain words)

- **Run programs as native code.** `exc FILE.exc` compiles to a native program (cached) and runs it. `exc build`
  writes the executable. It takes the gcc flags you know (`-O0`…`-O3`, `-march=native`, `-o`, `-Wall`).
- **Read like Python and stop mistakes early.** Errors come with a code, the exact spot, plain words and a suggested
  fix, before the program runs. Runtime errors (for example, an index past the end of a list) stop with the source
  line. They never print garbage.
- **Count money exactly and check units.** `$0.10 + $0.20` is exactly `$0.30`. Adding dollars to shares is a compile
  error. (Money and units run on the bootstrap path for now, not yet as native code.)
- **Records, lists, functions, recursion, text.** Lists and records behave as copies. Integers are checked 64-bit.
- **Give the same answer at every optimize level.** At every `-O` level except the opt-in `-Ofast`, output is
  identical, down to the last bit of every Float.
- **Speed vs C, single thread** (measured 2026-12-25 against the same algorithm in C, gcc 13.3; claimed only when the
  95% CI stays under 1 in two separate runs; SCORECARD §6b):
  - spectral-norm (B2): 0.32× the time of C -O2 and of C -O3 -march=native. It is about equal to hand-vectorized C,
    and C with `-ffast-math` (different output) is still 1.25× faster.
  - n-body (B1) at `-O max`: 0.93× C -O2. It does not beat C -O3 -march=native yet, and it ties at the default
    level.
  - fannkuch (B4) at `-O max`: 0.91× C. It ties at the default level.
  - binary-trees (B3): 0.24× malloc/free C, but 1.8-2.2× **slower** than C with a pool allocator.
  - There is no multi-core speed yet.
- **13 example programs** in [examples/](examples/README.md), each tested on every run of the test suite.

---

## Platforms

**Linux only for now** (x86_64 and ARM64), by owner decision on 2026-12-25: the core language and the standard
library come first, and every change is tested on Linux. macOS and Windows builds and tests are paused and will
return as their own milestone; until then the macOS and Windows downloads below stay at 0.1.1.

## Install

Pick your system. Each way gives you the `exc` command. No admin rights are needed for the one-line installers.

### Windows 10/11 (x64 and ARM64)
**Easiest:** download and double-click
[excession-windows-x64.msi](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-windows-x64.msi)
(ARM64 PCs: the `windows-arm64` file in the table below). Then open a **new** PowerShell window.

**Or, in PowerShell** (installs for your user only):
```powershell
irm https://raw.githubusercontent.com/muratagenc/excession/main/install.ps1 | iex
```

### macOS (Apple Silicon and Intel)
**Easiest:** download and double-click the `.pkg` for your Mac:
[Apple Silicon (M1-M4)](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-macos-arm64.pkg) ·
[Intel](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-macos-x86_64.pkg).
If macOS says the developer cannot be verified: right-click the file and choose "Open".

**Or, in Terminal:**
```sh
curl -fsSL https://raw.githubusercontent.com/muratagenc/excession/main/install.sh | sh
```

### Linux
**Ubuntu / Debian** (x86_64; ARM64: use `excession-linux-arm64.deb`):
```sh
curl -fLO https://github.com/muratagenc/excession/releases/latest/download/excession-linux-amd64.deb
sudo apt install ./excession-linux-amd64.deb
```
**Fedora / RHEL / openSUSE:**
```sh
sudo dnf install https://github.com/muratagenc/excession/releases/latest/download/excession-linux-noarch.rpm
```
**Any Linux, no sudo:**
```sh
curl -fsSL https://raw.githubusercontent.com/muratagenc/excession/main/install.sh | sh
```

### Check that it works
```sh
exc --version
```
Details, checksums, other CPUs and uninstalling: **[INSTALL.md](INSTALL.md)**.

## Hello, world

1. Make a file named `hello.exc` with this one line:
   ```excession
   print "Hello, world!"
   ```
2. Run it:
   ```sh
   exc hello.exc
   ```
3. You see:
   ```text
   Hello, world!
   ```

A native compiler (`exc build`, gcc-style `-O0`...`-O3`) is in development; see [ROADMAP.md](ROADMAP.md).

### All downloads

One link per system. Links always point at the newest release; check files against `SHA256SUMS.txt`
([how](INSTALL.md#5-verifying-downloads-with-sha256sumstxt)). Binaries are unsigned in 0.1 (expect a
SmartScreen/Gatekeeper prompt; see [INSTALL.md](INSTALL.md#4-standalone-binaries-no-python-required)).

| System | Download |
|---|---|
| **Windows** x64 | [excession-windows-x64.msi](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-windows-x64.msi) (installer) · [.zip](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-windows-x64.zip) |
| **Windows** ARM64 | [excession-windows-arm64.msi](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-windows-arm64.msi) · [.zip](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-windows-arm64.zip) *(if absent: pip below)* |
| **macOS** Apple Silicon | [excession-macos-arm64.pkg](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-macos-arm64.pkg) · [.tar.gz](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-macos-arm64.tar.gz) |
| **macOS** Intel | [excession-macos-x86_64.pkg](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-macos-x86_64.pkg) · [.tar.gz](https://github.com/muratagenc/excession/releases/download/v0.1.1/excession-macos-x86_64.tar.gz) |
| **Linux** x86_64 | [excession-linux-amd64.deb](https://github.com/muratagenc/excession/releases/latest/download/excession-linux-amd64.deb) · [excession-linux-noarch.rpm](https://github.com/muratagenc/excession/releases/latest/download/excession-linux-noarch.rpm) · [.tar.gz](https://github.com/muratagenc/excession/releases/latest/download/excession-linux-x86_64.tar.gz) |
| **Linux** ARM64 | [excession-linux-arm64.deb](https://github.com/muratagenc/excession/releases/latest/download/excession-linux-arm64.deb) · [excession-linux-noarch.rpm](https://github.com/muratagenc/excession/releases/latest/download/excession-linux-noarch.rpm) · [.tar.gz](https://github.com/muratagenc/excession/releases/latest/download/excession-linux-arm64.tar.gz) |
| **pip** (any OS, Python 3.10+) | `pip install excession` *(coming later: store packages wait until Excession is ready)* |
| **snap** (Linux) | `sudo snap install excession` *(coming later)* |

## A first look

```excession
# A trading rule: exact money, percentages, units, and an English-like `if`
fn buy(qty: Qty[shares], symbol: Str, price: Money[USD])
    let fee = 1% of (price * 3)
    let total = price * 3 + fee
    print "BUY {qty} of {symbol} at {price} (fee {fee}, total {total})"

let closes = [$118.50, $121.00, $120.50]
let price = $100.00
let avg = average(closes)

buy(3 shares, "SPY", price) if price < avg
```

```text
BUY 3 shares of SPY at $100.00 (fee $3.00, total $303.00)
```

Money is exact decimal (`$0.10 + $0.20` is exactly `$0.30`, never `0.30000000000000004`), and units are checked.

## Mistakes are caught before running — and explained

```excession
let cash = $500.00
let position = 3 shares
print cash + position
```

```text
error E040: Cannot combine dollars and shares with `+`.  (examples/money.exc:4:7)
  4 | print cash + position
            ^^^^^^^^^^^^^^^
  Convert or multiply to matching units (such as dollars + dollars) before adding.
  fix:  cash + price * 3
  help: run `exc explain E040` for details
```

Every error has a code, points at the exact spot, says what went wrong in plain words, and suggests a fix.
Typos get a "did you mean":

```text
error E010: Unknown name `mesage`. Did you mean `message`?  (examples/typo.exc:3:7)
```

---

## Try it in 60 seconds

You need only Python 3.10 or newer — nothing to install with pip.

```bash
git clone https://github.com/muratagenc/excession.git
cd excession
bin/exc examples/hello.exc            # compile to native code (cached) and run
bin/exc build examples/fizzbuzz.exc   # write a native executable ./examples/fizzbuzz
bin/exc examples/trading_rule.exc
bin/exc check examples/money.exc      # shows the error above
bin/exc hw                            # what hardware your machine has
bin/exc tune                          # suggestions for this machine; asks before any change
```

On Windows: `bin\exc.cmd examples\hello.exc` (or `python -m excession examples/hello.exc`).

You need a C compiler for native code (gcc or clang; see [INSTALL.md](INSTALL.md#c-compiler)). Without one,
`exc` says so and runs the program on the slower bootstrap path.

**Optimize levels**: the gcc flags you already know, with gcc's meanings (D-058). Results are identical at every
level except the opt-in `-Ofast`:

| flag | what it does |
|---|---|
| `-O0` (or `-O debug`, which adds `-g`) | fastest compile |
| `-O1`, `-O2` (default), `-O3`, `-Os` | gcc's optimize levels for the generated code |
| `-O max` (or `--optimize max`) | every speed lever: `-O3 -march=native -funroll-loops`, this exact CPU; the level measured vs C |
| `-Ofast` | opt-in fast-math: Float results may change in the last digits (exc prints a note) |
| `-march=X`, `-mtune=X`, `-g`, `-Wall`, `-Werror` | passed to the C compiler as in gcc |
| `-o FILE` | write the executable to FILE and do not run it (`exc hello.exc -o hello`) |
| `-j N` | threads for parallel loops (accepted now; used from native-2c) |
| `-v` | same as `--verbose` |

`--verbose` tells you whether the program ran as native code.

## Install

```sh
# Linux and macOS (no sudo)
curl -fsSL https://raw.githubusercontent.com/muratagenc/excession/main/install.sh | sh

# Windows PowerShell (x64 and ARM64, no admin rights)
irm https://raw.githubusercontent.com/muratagenc/excession/main/install.ps1 | iex
```

Per-OS and per-CPU instructions, checksums, and uninstalling: **[INSTALL.md](INSTALL.md)**.
Native packages (`apt`, Homebrew, winget, and more) are in progress.

---

## The language at a glance

| You write | It means |
|---|---|
| `print "hello"` | a complete program |
| `let x = 5` / `var total = 0` | a fixed name / a name that can change (typos can't create new names) |
| `"Hi {name}"` | text with a value inside |
| `for i in 1..10` | 1 to 10, inclusive (`1..<10` excludes 10) |
| `if items.is_empty()` | conditions must be true/false — no "empty means false" surprises |
| `7 / 2` → `3.5`, `7 div 2` → `3`, `7 mod 2` → `1` | clear division words; `%` only means percent |
| `$19.99 * 3` → `$59.97` | exact money |
| `5% of $200` → `$10.00` | percentages |
| `3 shares`, `200 days` | values with units, checked |
| `fn area(w, h)` | functions; types are worked out for you |
| `record Point` | your own data types, created as `Point(x: 3.0, y: 4.0)` |
| `use python "math"` | use Python libraries directly |

Lists and records behave as copies, so changing one variable never changes another by surprise.
The full design is in **[SPEC.md](SPEC.md)**.

## What works today, and what's next

| | Status |
|---|---|
| Compiler and runner (`exc FILE.exc`, `exc check`, `exc explain`, JSON errors for tools) | shipped in 0.1 |
| Money, percentages, `shares`/`days` units, English-like trailing `if` | shipped in 0.1 |
| Hardware check (`exc hw`: CPU, cores, SIMD, RAM, GPU, NPU/TPU) | shipped in 0.1 |
| Install-time tune check (`exc tune`: opt-in Excession settings, never edits existing files, D-049) | shipped in 0.1.1 |
| Installers for Linux, macOS and Windows (x86_64 and ARM64) | shipped in 0.1 |
| Native packages: apt, Homebrew, winget, Scoop, Chocolatey, Snap, Flatpak, Docker, Nix, PyPI | in progress |
| First measured benchmarks (SCORECARD §6) | shipped in 0.1.1 |
| Parallel loops on all CPU cores (`par`, perf-2) | planned |
| Effects, contracts, currencies, `match`, formatter, structured concurrency | planned (0.2) |
| Native compiler through C for the typed core (numbers, text, lists, records, functions, `math`), `exc build`, gcc-style `-O` levels | shipped in 0.2.0 (money/units still on the bootstrap path) |
| Memory model, multithreading, SIMD, parallel loops on all cores | planned (0.3) |
| Editor support, AI-agent tools, packages, online playground — public launch | planned (0.4) |
| Arrays on GPUs and TPUs (0.5) · quantum programs (0.6) · certified profile for implant-class devices (0.7) · translated keywords and user studies (0.8) | planned |

Every phase, task and acceptance test: **[ROADMAP.md](ROADMAP.md)** · all 123 features from 70 years of
languages and where each lands: **[FEATURES.md](FEATURES.md)** · goals: **[VISION.md](VISION.md)**.

---

## How it's built

Every step starts as a written brief from Murat. Ten AI models (Claude Opus, Sonnet, Haiku and Claude Code,
Google Gemini, OpenAI ChatGPT, DeepSeek, Kimi and others) answer it independently, debate, and the leader writes
the decision and the code. Tests must pass, and Claude Code reviews the result before it is published here.
Nothing is hidden: every brief and full debate transcript is in [`debates/`](debates/), and every decision —
including who disagreed — is in [decisions.md](decisions.md).

Team and process: [TEAM.md](TEAM.md) · rules: [RULES.md](RULES.md) · governance: [GOVERNANCE.md](GOVERNANCE.md) ·
contributing: [CONTRIBUTING.md](CONTRIBUTING.md) · proposals: [eep/](eep/0000-template.md) ·
trademarks: [TRADEMARKS.md](TRADEMARKS.md) · task board: [BOARD.md](BOARD.md) ·
research behind the plan: [reports/](reports/Designing%20a%20new%20language%20from%20scratch.md).

Run the full test suite (unit tests, every example in the spec, seeded beginner errors, installers):

```bash
python3 -m unittest discover -s tests -t .
```

## Author and license

Created and owned by **Murat Ahmet Genc** (see [AUTHORS.md](AUTHORS.md)).
Copyright 2026 Murat Ahmet Genc. Licensed under Apache-2.0 with the LLVM exception (SPDX `Apache-2.0 WITH LLVM-exception`,
the license Swift and LLVM use; [LICENSE](LICENSE), [NOTICE](NOTICE)). Programs you compile with Excession are yours:
you may ship them without Excession's notice or license text.

Contact: Murat Ahmet Genc, muratagenc@gmail.com. Security reports: see [SECURITY.md](SECURITY.md).

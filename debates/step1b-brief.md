STEP 1b — INSTALLERS FOR EVERY OS AND CPU (Murat's order: "we need to provide installation files for windows, osx,
linux etc" ... "and also, different cpu platforms too"). Read .debating.md (Decision mandate, Authorship) first.
Step 1a built the 0.1 toolchain (pure Python, standard library only). Now make it installable by anyone.

Deliver, decide, build, test — all in this session:
1. pyproject.toml (no build dependencies beyond setuptools): package `excession`, console command `exc`,
   requires-python >=3.10, license Apache-2.0, author Murat A. Genc. It is a pure-Python wheel (py3-none-any), so
   `pipx install` / `pip install` works on every OS and CPU Python supports.
2. install.sh (Linux + macOS, any CPU): checks for Python 3.10+, installs into ~/.local/share/excession, puts `exc`
   in ~/.local/bin, prints how to add it to PATH. Also `uninstall.sh`. Must run from a clone or via
   `curl -fsSL https://raw.githubusercontent.com/muratagenc/excession/main/install.sh | sh`.
3. install.ps1 + exc.cmd (Windows 10/11, x64 and ARM64): same behaviour, user folder, no admin rights needed.
4. Standalone binaries (no Python needed) built by GitHub Actions on a version tag (v*), one per platform:
   linux-x86_64 (`ubuntu-latest`), linux-arm64 (`ubuntu-24.04-arm`), macos-arm64 Apple Silicon (`macos-14` / `macos-15`),
   macos-x86_64 Intel (verify active GitHub runner label at build time — `macos-15-intel` or universal2 fallback if
   retired; do NOT use retired `macos-13`), windows-x64 (`windows-latest`), windows-arm64 (`windows-11-arm` if available
   on the repo plan, else document pure wheel fallback).
   Use PyInstaller --onefile in CI only (never a dependency of the toolchain). Each job runs the binary on an
   example before uploading. Attach all binaries + SHA256SUMS.txt to the GitHub Release. Also build the wheel and
   sdist and attach them.
5. CI test matrix on every push: Linux, macOS and Windows; x86_64 and ARM64 where GitHub offers runners;
   Python 3.10 and 3.12. Line endings and paths must work on Windows (.gitattributes).
6. INSTALL.md: per-OS, per-CPU instructions (installer script, pipx, binary download), how to check the download
   (SHA256), how to uninstall; README gets a short "Install" section linking it. Be honest: Windows/macOS binaries
   are unsigned in 0.1, so say what warning the user will see (SmartScreen / Gatekeeper) and how to get past it.
7. Tests that can run here (Linux): install.sh into a temp HOME and run `exc run examples/hello.exc`; wheel builds
   and installs into a temp venv; pyproject metadata (author, license, entry point) is correct.
8. HARDWARE CHECK (Murat's order: "must check the hw of the pc they're installing, and take advantage of all
   available hw resources, including gpu, tpu etc"; follow D-019 from the decision round). Every installer, and a
   new `exc hw` command, detects and shows: OS, CPU architecture/model/cores, SIMD features, RAM, GPUs (nvidia-smi,
   rocm-smi, Apple Metal via system_profiler, Windows via Get-CimInstance/WMI, /sys and lspci on Linux), NPUs/TPUs
   (/dev/accel*, Apple Neural Engine on Apple Silicon, Intel/Qualcomm NPU devices) — standard library + system
   tools only, never failing if a tool is missing. Save the profile to the user's config folder as JSON (`hw.json` v1,
   including a `unified_memory` flag), and print a plain-English summary: what was found and what Excession 0.1 uses
   today (single-core Python + hardware report) vs 0.1.1 (multi-core CPU `par`, D-038), 0.3 (C threads + SIMD), and
   0.5 (GPU/TPU offload). Tests with faked tool outputs for each OS. (Rule 2 / D-018: copy generic `hwprofile` into
   `~/swhouse/libs/sharedlib` with tests; never import it.)
Keep all existing tests passing: python3 -m unittest discover -s tests -t .

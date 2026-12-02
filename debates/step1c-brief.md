STEP 1c — THE FULL INSTALLATION SET: native packages for every package manager (Murat's order: "we need to provide
a full installation set files. also, for linux, how do we get `sudo apt install excession` work?").
Read .debating.md (Decision mandate, Authorship) first. Builds on step 1b (installers, binaries, hardware check).

Build all packaging + GitHub Actions automation in this repo (no secrets in the repo; signing keys and accounts are
Murat's one-time steps, listed in PACKAGING.md with exact commands):
1. Debian/Ubuntu `.deb` (amd64 + arm64 for the binary; also an `Architecture: all` package that uses system
   python3 >= 3.10) — built with standard tools in CI. Includes `exc` on PATH, man page, shell completions,
   copyright file (Apache-2.0, Copyright 2026 Murat A. Genc).
2. Own signed APT repository published to GitHub Pages by CI on each release (reprepro or apt-ftparchive; Release
   file signed with a GPG key stored as a GitHub Actions secret). Users run ONE setup line (keyring + sources entry,
   the modern signed-by way), then `sudo apt install excession` and get updates via `apt upgrade`.
3. Launchpad PPA files (debian/ source package) so `sudo add-apt-repository ppa:muratagenc/excession` works once
   Murat creates the PPA.
4. Path to the official Debian/Ubuntu archives (`apt install` with no setup): write the plan only — Debian policy
   compliance (lintian clean), ITP bug, sponsor via mentors.debian.net, then Ubuntu sync; realistic timing.
5. Fedora/RHEL `.rpm` (spec file) + COPR instructions; Arch Linux AUR PKGBUILD; Alpine APKBUILD.
6. macOS: Homebrew tap formula (muratagenc/homebrew-excession) — `brew install muratagenc/excession/excession`;
   `.pkg` installer.
7. Windows: winget manifest, Scoop manifest, Chocolatey package, and an MSI (WiX) installer — x64 and ARM64.
8. Universal: pip/pipx (from 1b), Docker image (multi-arch amd64/arm64), Snap and Flatpak manifests, Nix flake.
9. Every package runs the same post-install check: `exc --version` and `exc hw`.
10. PACKAGING.md: what exists, how each is built and published, Murat's one-time steps (accounts, keys,
    submissions) in order, and status labels (built in CI / published / submitted / accepted).
11. Tests that run here: build the .deb and inspect it (dpkg-deb), lint the RPM spec and PKGBUILD where tools
    exist (skip cleanly if not), validate every manifest's JSON/YAML, and check versions are identical everywhere.
Keep all tests passing: python3 -m unittest discover -s tests -t .

AUTOMATE MURAT'S STEPS (Murat: "we need to automate all those package installation tasks that i'm supposed to do
manually"). Design goal: after a ONE-TIME guided setup, a release is one command and everything publishes itself.
A. Prefer channels that need no extra account, using only the repo's own GITHUB_TOKEN in Actions:
   GitHub Releases (binaries, wheel, .deb/.rpm/.msi/.pkg), own APT repo on GitHub Pages, own Homebrew tap repo,
   own Scoop bucket repo, Docker image on GitHub Container Registry (ghcr.io, not Docker Hub), Flatpak bundle and
   Nix flake from the repo itself.
B. tools/setup-publishing.sh — run once by Murat; everything automatic except what only a person may do:
   - checks `gh` is installed and logged in (if not, prints the one command to run, e.g. `sudo apt install gh`
     then `gh auth login`);
   - generates the package-signing GPG key with no prompts (stored only in the user's keyring + as a GitHub
     Actions secret via `gh secret set`; public key published in the repo/APT site);
   - creates the tap and bucket repos with `gh repo create`, enables GitHub Pages, sets all secrets/variables;
   - for third-party registries that require Murat's own account (PyPI, Launchpad PPA, AUR, COPR, Snap Store,
     Chocolatey, winget, Flathub): opens each sign-up/token page in the browser one at a time, waits for Murat to
     paste the token, and stores it with `gh secret set` — never echoing it, never writing it to disk in the repo.
     Use token-free methods where they exist (PyPI trusted publishing; winget via a PR bot action).
   - idempotent: safe to run again; `--status` shows what's done and what's missing.
C. tools/release.sh X.Y.Z — bumps the version everywhere, runs all tests, tags, pushes; CI then builds, signs,
   publishes to every channel that is set up, skips (and reports) the ones that aren't, and posts a summary.
D. What CANNOT be automated, stated plainly in PACKAGING.md: creating third-party accounts and accepting their
   terms (Murat), paid code-signing certificates for Windows/macOS (a purchase Murat decides on), human review at
   Debian/Flathub/winget. Everything else must be automatic.
Tests: setup-publishing.sh --dry-run and release.sh --dry-run run here without network or accounts.

MURAT'S ANSWERS (2026-12-02) — build exactly this:
- Stores ON: PyPI (trusted publishing, no token), Linux stores (Ubuntu PPA on Launchpad, Snap Store, Arch AUR,
  Fedora COPR, Flathub), Windows stores (winget, Chocolatey) — plus the no-account channels (GitHub Releases, own
  APT repo on Pages, Homebrew tap, Scoop bucket, ghcr.io Docker, Nix).
- Code signing: NOT NOW. INSTALL.md explains the Windows SmartScreen / macOS Gatekeeper first-run steps; the
  workflow has signing hooks that stay off until secrets exist.
- Maintainer email in every package: 11024858+muratagenc@users.noreply.github.com, name "Murat A. Genc".
- Releases: only when Murat says "release". Claude Code reviews, then runs tools/release.sh X.Y.Z. No automatic
  publishing on push; CI on push only builds and tests.
- Secrets: GitHub Actions secrets (encrypted) for CI; a local copy only where a tool needs it, in
  ~/.config/excession/keys.txt (mode 600, outside the repo, KEY=value lines). The GPG private key lives in the
  user's keyring plus an encrypted backup file ~/.config/excession/signing-key.asc.gpg (mode 600). Never in the
  repo, never printed. .gitignore must block *.asc, *.key, keys.txt, .env.

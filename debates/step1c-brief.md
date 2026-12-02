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

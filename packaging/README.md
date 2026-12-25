# Packaging sources

Excession is created and owned by **Murat Ahmet Genc**. Copyright 2026 Murat Ahmet Genc; Apache-2.0 WITH LLVM-exception.

These files are **build definitions, not published packages**. `python3 -m excession.packaging render DIR`
renders every versioned manifest from `excession/__init__.py` (D-046). Hashes in test renders are deliberately
all zero; CI replaces them with release-asset SHA-256 values before publication. Never publish a zero-hash
manifest.

- `debian/`: shared man page, completions, machine-readable copyright, and Python-package layout.
- `launchpad/debian/`: source-package input for a Launchpad PPA; it is not the official Debian package.
- `apt/`: apt-ftparchive repository layout and public-key destination. The public key is an explicit exception to
  `*.asc` in `.gitignore`; private keys are never stored here.
- `homebrew/`, `scoop/`, `winget/`, `chocolatey/`, `windows/`: macOS and Windows package definitions.
- `rpm/`, `aur/`, `alpine/`, `snap/`, `flatpak/`, `docker/`, `nix/`: Linux and universal definitions.

Automatic store publishing (D-052): `.github/workflows/publish.yml` runs after a successful tag release and
uploads the release's own wheel + sdist to PyPI (trusted publishing, checked against `SHA256SUMS.txt`) and builds,
smoke-tests and uploads the snap (`edge` always, `stable` for numeric `vX.Y.Z` tags). Owner one-time steps:
[../RENAME.md](../RENAME.md) step 6; `tools/setup-publishing.sh` prints them. Snap plugs: `home` (auto-connects),
`hardware-observe` + `system-observe` (need a Snap Store auto-connect request; `exc hw` degrades without them). Generic algorithms: **no sharedlib copy**
is needed for package templates; the stdlib ar/deb inspector is excession-specific test infrastructure (D-018).

# Brief: publish-1 — automatic publishing to PyPI (pip) and the Snap Store (Murat's order, 2026-12-07)

## Step / Goal
Murat chose: "automatic store publishing" for pip and snap. When Murat says "release" and the tag is pushed
(`tools/release.sh`), GitHub Actions must publish gencai to **PyPI** (`pip install gencai`) and the **Snap Store**
(`sudo snap install gencai`), in addition to the GitHub release files that already work.

## Facts
- `release.yml` builds binaries, .deb, wheel, sdist, SHA256SUMS; there is NO PyPI or Snap upload today.
- `tools/setup-publishing.sh` already expects a workflow `publish.yml` with GitHub environment `pypi` and the secret
  `SNAPCRAFT_STORE_CREDENTIALS`. Keep those names (or fix the script to match — decide).
- `packaging/snap/snapcraft.yaml` exists (core24, strict, python3-minimal, `@VERSION@` placeholder).
- PyPI name `gencai` and snap name `gencai` were free on 2026-12-07.

## Decide, then build
1. **PyPI:** trusted publishing (OIDC, `pypa/gh-action-pypi-publish`, `id-token: write`, environment `pypi`),
   uploads the SAME wheel+sdist release.yml built (checksums must match SHA256SUMS). TestPyPI dry-run path
   (manual `workflow_dispatch` with `target: testpypi`).
2. **Snap:** build amd64 + arm64 (snapcraft remote-build or `snapcore/action-build`), upload with
   `snapcore/action-publish` to channel `edge` on every release tag, `stable` only for non-prerelease tags.
   Decide strict confinement plugs needed for `gencai hw`/tune (hardware-observe, system-observe, opengl …)
   and say which need Snap Store manual review. Smoke-test the built snap (`gencai examples/hello.gai`) in CI.
3. Jobs must SKIP with a clear notice (not fail the release) when the store credentials/publisher are not set up yet.
4. Re-runs must be safe (already-uploaded version → skip, not fail).
5. Docs: INSTALL.md gets pip and snap install lines (marked "after first release"); RENAME.md/packaging README
   list the one-time owner steps below; `tools/setup-publishing.sh` prints them.
6. Tests: workflow YAML validated (tools/validate-yaml.py), a test that publish.yml uses trusted publishing (no
   API token), uploads only files listed in SHA256SUMS, and skips cleanly without secrets.

## Also in this step: downloads for Windows, macOS and Linux (Murat, 2026-12-07)
"It should have Windows, Apple OS, Linux versions to download."
- Every GitHub release must carry gencai-named downloads (no `exc`/`excession` asset names): Windows x64+ARM64
  (**.msi installer** from packaging/windows/gencai.wxs, plus .zip), macOS Apple Silicon + Intel (.pkg + .tar.gz),
  Linux x86_64 + ARM64 (.deb, .rpm, .tar.gz), wheel + sdist, SHA256SUMS. Build the .msi in release.yml (WiX), test
  install/uninstall on windows-latest in CI.
- README: a "Download" section near the top with one obvious link/command per system (Windows, macOS, Linux, pip,
  snap), pointing at `releases/latest/download/<stable file name>` so links never go stale; same in INSTALL.md.
- Test: a test checks release.yml asset names match the README/INSTALL links and contain no old name.

## One-time steps only Murat can do (document them; do NOT do them)
- pypi.org → Publishing → Add a pending publisher: project `gencai`, owner `muratagenc`, repo `gencai`,
  workflow `publish.yml`, environment `pypi`.
- snapcraft.io Ubuntu One account → `snapcraft register gencai` → `snapcraft export-login` → GitHub secret
  `SNAPCRAFT_STORE_CREDENTIALS` (Claude Code stores it).

## Rules
- Branch `publish-1` (from `perf-1`). Commit locally only; no push, no tag, no release, no account sign-ups.
- Credit: Murat A. Genc (@muratagenc) creator, owner and lead designer; maintainer email = GitHub noreply.
- Do not touch the stash or tests/test_seeded_errors.py. Rule 2: answer the sharedlib question.

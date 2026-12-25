# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""D-052 publish-1: store publishing workflow, stable download names, snap recipe (stdlib only)."""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _job_block(text: str, job: str) -> str:
    """Text of one top-level job (2-space indented key under jobs:)."""
    m = re.search(rf"(?ms)^  {re.escape(job)}:\n(.*?)(?=^  [A-Za-z0-9_-]+:\n|\Z)", text.split("\njobs:\n", 1)[1])
    assert m, f"job {job} not found"
    return m.group(1)


class PublishWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.pub = (WF / "publish.yml").read_text(encoding="utf-8")
        self.rel = (WF / "release.yml").read_text(encoding="utf-8")

    def test_triggered_by_release_workflow_run_not_release_event(self):
        rel_name = re.search(r"(?m)^name: (.+)$", self.rel).group(1).strip()
        self.assertIn(f'workflows: ["{rel_name}"]', self.pub)
        self.assertIn("workflow_run:", self.pub)
        self.assertIn("conclusion == 'success'", self.pub)
        # GITHUB_TOKEN-created releases never fire `on: release`; trusted publishing rejects workflow_call.
        self.assertNotRegex(self.pub, r"(?m)^  release:")
        self.assertNotIn("workflow_call", self.pub)
        self.assertRegex(self.pub, r"options: \[testpypi, pypi\]")

    def test_trusted_publishing_only_no_token(self):
        self.assertEqual(self.pub.count("id-token: write"), 1)
        self.assertIn("id-token: write", _job_block(self.pub, "pypi"))
        self.assertNotIn("id-token", _job_block(self.pub, "resolve"))
        self.assertNotIn("id-token", _job_block(self.pub, "snap"))
        for bad in ("password:", "PYPI_API_TOKEN", "PYPI_TOKEN", "__token__"):
            self.assertNotIn(bad, self.pub)
        self.assertIn("name: ${{ needs.resolve.outputs.index }}", _job_block(self.pub, "pypi"))
        self.assertEqual(self.pub.count("skip-existing: true"), 2)

    def test_uploads_only_verified_release_wheel_and_sdist(self):
        resolve = _job_block(self.pub, "resolve")
        self.assertIn('-p "excession-$V-py3-none-any.whl" -p "excession-$V.tar.gz" -p SHA256SUMS.txt', resolve)
        self.assertIn("sha256sum -c --ignore-missing SHA256SUMS.txt", resolve)
        self.assertIn("-eq 2", resolve)
        self.assertNotRegex(self.pub, r"python -m build|pip install build")  # never rebuilds
        self.assertIn("packages-dir: dist/", self.pub)

    def test_skips_cleanly_without_store_setup(self):
        # secrets.* is not allowed in if: expressions; the snap secret is tested inside a step.
        for line in self.pub.splitlines():
            if line.strip().startswith("if:"):
                self.assertNotIn("secrets.", line)
        self.assertIn("if: vars.PYPI_PUBLISH != 'true'", self.pub)
        self.assertIn("if: vars.PYPI_PUBLISH == 'true'", self.pub)
        self.assertIn("::notice title=PyPI skipped::", self.pub)
        self.assertIn("::notice title=Snap skipped::", self.pub)
        self.assertIn("SNAPCRAFT_STORE_CREDENTIALS", self.pub)
        self.assertIn("::notice title=Snap already uploaded::", self.pub)  # re-run safety

    def test_snap_channels_follow_release_sh_version_rule(self):
        self.assertIn('CHANNELS="edge,stable"', self.pub)
        self.assertIn(r"'^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'", self.pub)
        self.assertIn('[ "$EVENT" = "workflow_run" ] &&', self.pub)  # manual runs: edge only
        self.assertIn("ubuntu-24.04-arm", _job_block(self.pub, "snap"))
        self.assertIn("exc run examples/hello.exc", self.pub)

    def test_third_party_actions_pinned_by_sha(self):
        for ref in re.findall(r"uses: ([\w.-]+/[\w.-]+)@(\S+)", self.pub):
            if not ref[0].startswith("actions/"):
                self.assertRegex(ref[1], r"^[0-9a-f]{40}$", ref)

    def test_setup_script_matches_names(self):
        sh = _read("tools/setup-publishing.sh")
        for needle in ("publish.yml", "environment pypi", "PYPI_PUBLISH", "SNAPCRAFT_STORE_CREDENTIALS",
                       "snapcraft register excession", "hardware-observe"):
            self.assertIn(needle, sh)
        self.assertNotIn("PACKAGING.md", sh)

    def test_workflow_yaml_validates(self):
        r = subprocess.run([sys.executable, "tools/validate-yaml.py", ".github/workflows"], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for path in WF.glob("*.yml"):
            self.assertNotIn("\t", path.read_text(encoding="utf-8"), path)

    def test_ci_requires_pyyaml_and_selftests_broken_yaml(self):
        tests_yml = _read(".github/workflows/tests.yml")
        self.assertIn("pip install pyyaml", tests_yml)
        self.assertIn("validate-yaml.py --require .github/workflows", tests_yml)
        self.assertIn("accepted broken YAML", tests_yml)

    def test_require_flag_fails_without_pyyaml_or_on_broken_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            shadow = Path(tmp) / "shadow"
            shadow.mkdir()
            (shadow / "yaml.py").write_text("raise ImportError('hidden for test')\n")
            env = dict(os.environ, PYTHONPATH=str(shadow))
            env.pop("EXCESSION_REQUIRE_YAML", None)
            run = lambda *a: subprocess.run([sys.executable, "tools/validate-yaml.py", *a], cwd=ROOT, env=env,
                                            capture_output=True, text=True)
            self.assertEqual(run(".github/workflows").returncode, 0)  # local skip stays allowed
            self.assertNotEqual(run("--require", ".github/workflows").returncode, 0)
            if importlib.util.find_spec("yaml") is None:  # probe only; tests stay stdlib-only
                self.skipTest("PyYAML not installed: parse-error half runs in CI")
            bad = Path(tmp) / "bad"
            bad.mkdir()
            (bad / "bad.yml").write_text("key: [unclosed\n")
            env.pop("PYTHONPATH")
            self.assertNotEqual(run("--require", str(bad)).returncode, 0)
            self.assertNotEqual(run("--require", str(Path(tmp) / "shadow")).returncode, 0)  # zero files


class DownloadNamesTest(unittest.TestCase):
    LINK = re.compile(r"releases/latest/download/([A-Za-z0-9._-]+)")
    PINNED = re.compile(r"releases/download/v0\.1\.1/(excession-(?:macos|windows)-[A-Za-z0-9._-]+)")

    def _required(self) -> set[str]:
        rel = (WF / "release.yml").read_text(encoding="utf-8")
        block = rel.split("for req in", 1)[1].split("; do", 1)[0]
        return set(re.findall(r'"([^"]+)"', block))

    def test_required_assets_cover_every_system(self):
        req = self._required()
        # macOS/Windows PAUSED (owner, 2026-12-25): Linux assets only; docs link macOS/Windows to the v0.1.1 release.
        for name in ("excession-linux-x86_64.tar.gz", "excession-linux-arm64.tar.gz", "excession-linux-amd64.deb",
                     "excession-linux-arm64.deb", "excession-linux-noarch.rpm"):
            self.assertIn(name, req)
        for name in req:
            self.assertNotRegex(name, r"\d+\.\d+|\$")  # stable names: no version, no tag variable

    def test_doc_links_match_release_assets(self):
        optional = {"excession-windows-arm64.msi", "excession-windows-arm64.zip"}
        req = self._required()
        for doc in ("README.md", "INSTALL.md"):
            links = set(self.LINK.findall(_read(doc)))
            self.assertTrue(links, doc)
            self.assertEqual(links - req - optional, set(), f"{doc} links to assets release.yml does not build")
            self.assertEqual(req - links, set(), f"{doc} misses a download link")
            self.assertIn("pip install excession", _read(doc))
            # paused platforms point at the last release that built them, never at "latest"
            self.assertFalse(re.search(r"releases/latest/download/excession-(macos|windows)", _read(doc)), doc)
            if doc == "README.md":
                self.assertTrue(self.PINNED.findall(_read(doc)), doc)
            self.assertIn("sudo snap install excession", _read(doc))

    def test_no_old_names_in_assets(self):
        texts = {p: _read(p) for p in (".github/workflows/release.yml", "README.md", "INSTALL.md",
                                       "packaging/scoop/excession.json", "packaging/winget/MuratAGenc.Excession.installer.yaml",
                                       "packaging/chocolatey/tools/chocolateyinstall.ps1", "excession/packaging.py")}
        for path, text in texts.items():
            self.assertNotRegex(text, r"gencai-|exc-v[@0-9$]|exc-\$\{|exc-\$tag", path)  # rename-compat: guard
        rel = texts[".github/workflows/release.yml"]
        self.assertIn("-arch x64", rel)
        self.assertIn("-arch arm64", rel)
        self.assertIn("msiexec -ArgumentList \"/x", rel)
        self.assertIn('compgen -G "release-assets/excession-[0-9]*.tar.gz"', rel)


class SnapAndPackagingTest(unittest.TestCase):
    def test_snap_smoke_test_saves_under_strict_confinement(self):
        # D-052 dispute 3: the smoke test must save hw.json (not only --no-save) and find it under ~/snap/excession.
        snap_job = _job_block(_read(".github/workflows/publish.yml"), "snap")
        self.assertIn("exc hw --no-save", snap_job)
        self.assertRegex(snap_job, r"(?m)^\s+exc hw > /tmp/snap-hw\.txt")
        self.assertIn('$HOME/snap/excession', snap_job)
        self.assertIn("SNAP_USER_DATA fallback", snap_job)

    def test_snapcraft_core24(self):
        snap = _read("packaging/snap/snapcraft.yaml")
        self.assertIn("base: core24", snap)
        self.assertRegex(snap, r"(?m)^platforms:\n  amd64:\n  arm64:")
        self.assertNotRegex(snap, r"(?m)^architectures:")
        self.assertIn("stage-packages: [python3]", snap)
        self.assertNotIn("[python3-minimal]", snap)
        self.assertIn("plugin: nil", snap)
        self.assertIn("plugs: [home, hardware-observe, system-observe]", snap)

    def test_packaging_sources_exist(self):
        from excession import packaging
        for rel in packaging.TEMPLATE_FILES:
            self.assertTrue((ROOT / "packaging" / rel).is_file(), rel)
        for rel in ("rpm/excession.spec", "aur/PKGBUILD", "launchpad/debian/rules"):
            self.assertNotIn("_gencai", _read("packaging/" + rel))  # rename-compat: guard

    @unittest.skipUnless(shutil.which("dpkg-deb"), "dpkg-deb not installed")
    def test_build_deb_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, "-m", "excession.packaging", "build-deb", tmp, "--package",
                                "python3-excession", "--architecture", "all"], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])
            debs = list(Path(tmp).glob("python3-excession_*_all.deb"))
            self.assertEqual(len(debs), 1)
            listing = subprocess.run(["dpkg-deb", "-c", str(debs[0])], capture_output=True, text=True).stdout
            self.assertIn("man1/exc.1.gz", listing)
            self.assertIn("vendor-completions/_exc", listing)


if __name__ == "__main__":
    unittest.main()


class ChecksumFileTests(unittest.TestCase):
    """SHA256SUMS.txt must never list itself (0.2.0/0.2.1 shipped an empty-file self-entry, so `sha256sum -c` failed)."""

    def test_release_checksums_exclude_the_checksum_file(self):
        wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        self.assertIn("! -name SHA256SUMS.txt", wf)
        self.assertIn("> ../SHA256SUMS.txt", wf)
        self.assertIn("sha256sum -c SHA256SUMS.txt", wf)


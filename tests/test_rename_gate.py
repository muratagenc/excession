# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""rename-4 gate (2026-12-14): the dropped name "gencai" / `.gai` may appear only in history files."""
from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = re.compile(r"gencai|\.gai\b", re.IGNORECASE)

# Whole files/folders where the old name is allowed: history (left as written), the shim, and rename notes.
ALLOWED_PREFIXES = (
    "debates/", "logs/", "state/", "research_notes/", "reports/", ".proj/",
)
ALLOWED_FILES = {
    "decisions.md", "RENAME.md", "CHANGELOG.md", ".debating.md",
    "tests/test_rename_gate.py",
}
# Single lines: a `rename-compat` marker on the line or the line above, or the README history note.
MARKER = "rename-compat"
ALLOWED_LINE = re.compile(r"briefly called \"gencai\"")


def _repo_files() -> list[str]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        raise unittest.SkipTest("git not available; rename gate needs the file list")
    return [f for f in out.splitlines() if f and (ROOT / f).is_file()]


def find_violations() -> list[str]:
    bad: list[str] = []
    for rel in _repo_files():
        if rel.startswith(ALLOWED_PREFIXES) or rel in ALLOWED_FILES:
            continue
        if OLD.search(rel):
            bad.append(f"{rel}: old name in file name")
        try:
            lines = (ROOT / rel).read_bytes().decode("utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for i, line in enumerate(lines):
            if not OLD.search(line):
                continue
            prev = lines[i - 1] if i else ""
            if MARKER in line or MARKER in prev or ALLOWED_LINE.search(line):
                continue
            bad.append(f"{rel}:{i + 1}: {line.strip()[:100]}")
    return bad


class RenameGateTests(unittest.TestCase):
    def test_old_name_only_in_allowlist(self):
        bad = find_violations()
        self.assertEqual(bad, [], "dropped name gencai outside the rename-4 allowlist:\n" + "\n".join(bad))

    def test_gate_catches_a_stray_use(self):
        # The gate must not be a no-op: an unmarked line in a normal file is reported.
        probe = ROOT / "tests" / "_rename_probe.md"
        probe.write_text("This mentions gencai.\n", encoding="utf-8")
        try:
            self.assertTrue(any(v.startswith("tests/_rename_probe.md:1") for v in find_violations()))
        finally:
            probe.unlink()


if __name__ == "__main__":
    unittest.main()

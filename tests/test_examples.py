# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Every example in examples/ must print exactly its *.expected.txt (owner order 2026-12-24, D-063):
- through the CLI on the bootstrap path (`--backend=python`) and the normal way (`exc FILE.exc`, native when it can);
- compiled natively at -O0, -O2 and -O3 wherever the native back end supports the example: same exit code and the
  same stdout as the bootstrap path (byte for byte). Native runs skip cleanly when no C compiler is installed."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from excession import native

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
CC = native.find_cc()
LEVELS = ("O0", "O2", "O3")
MIN_EXAMPLES = 10
MIN_NATIVE = 8     # examples the native back end must cover (the rest: money, Python interop, compile errors)


def _expected(exc_file: Path) -> tuple[int, str]:
    raw = exc_file.with_suffix(".expected.txt").read_text(encoding="utf-8")
    first, _, body = raw.partition("\n")
    if not first.startswith("exit:"):
        raise AssertionError(f"{exc_file.name}: expected file must start with 'exit: N'")
    return int(first.split(":", 1)[1].strip()), body


def _cli(rel: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "excession", "run", *extra, rel], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8")


class ExamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.mkdtemp(prefix="exc-examples-test-")
        cls.old = {k: os.environ.get(k) for k in ("XDG_CACHE_HOME", "EXCESSION_CACHE")}
        os.environ["XDG_CACHE_HOME"] = cls.tmp
        os.environ["EXCESSION_CACHE"] = "on"

    @classmethod
    def tearDownClass(cls) -> None:
        for k, v in cls.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def files(self) -> list[Path]:
        exc_files = sorted(EXAMPLES.glob("*.exc"))
        self.assertGreaterEqual(len(exc_files), MIN_EXAMPLES)
        return exc_files

    def test_every_example_has_a_comment_and_is_listed(self) -> None:
        readme = (EXAMPLES / "README.md").read_text(encoding="utf-8")
        for f in self.files():
            with self.subTest(example=f.name):
                self.assertTrue(f.read_text(encoding="utf-8").startswith("# "), "first line: what it shows")
                self.assertTrue(f.with_suffix(".expected.txt").exists())
                self.assertIn(f.name, readme)

    def test_every_example_matches_expected_output(self) -> None:
        for exc_file in self.files():
            expected_exit, body = _expected(exc_file)
            rel = exc_file.relative_to(ROOT).as_posix()
            for mode in (("--backend=python",), ()):
                with self.subTest(example=exc_file.name, mode=mode or "exc FILE.exc"):
                    proc = _cli(rel, *mode)
                    self.assertEqual(proc.returncode, expected_exit, f"{rel}: stdout={proc.stdout!r} "
                                                                     f"stderr={proc.stderr!r}")
                    actual = proc.stdout if expected_exit == 0 else proc.stderr
                    self.assertEqual(actual, body, f"{rel} output mismatch")
                    self.assertNotIn("Traceback", proc.stderr)

    @unittest.skipIf(CC is None, "no C compiler on this machine (native examples skipped)")
    def test_examples_native_at_every_level_match_the_bootstrap_path(self) -> None:
        covered = []
        for exc_file in self.files():
            rel = exc_file.relative_to(ROOT).as_posix()
            src = exc_file.read_text(encoding="utf-8")
            boot = _cli(rel, "--backend=python")
            csrc, why = native.generate(src, rel)
            if csrc is None:
                continue  # not in the native subset yet (or a compile error example): bootstrap test above covers it
            covered.append(exc_file.name)
            for level in LEVELS:
                with self.subTest(example=exc_file.name, level=level):
                    nat = native.prepare(src, rel, level)
                    self.assertIsNotNone(nat.exe, nat.reason)
                    r = subprocess.run([nat.exe], capture_output=True, text=True, encoding="utf-8")
                    self.assertEqual(r.returncode, boot.returncode, r.stderr)
                    self.assertEqual(r.stdout, boot.stdout)
        self.assertGreaterEqual(len(covered), MIN_NATIVE, f"native covers only {covered}")


if __name__ == "__main__":
    unittest.main()

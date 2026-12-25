# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""CLI tests for `bin/exc` and `python3 -m excession` (run, check, check --format=json, explain)."""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from excession import __main__ as app

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_run_hello_and_check_clean(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = app.main(["run", str(ROOT / "examples" / "hello.exc")])
        self.assertEqual(rc, 0)
        self.assertEqual(out.getvalue().strip(), "Hello from Excession 0.1!")

        rc_check = app.main(["check", str(ROOT / "examples" / "hello.exc")])
        self.assertEqual(rc_check, 0)

    def test_check_json_format_ndjson(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = app.main(["check", "--format=json", str(ROOT / "examples" / "money.exc")])
        self.assertEqual(rc, 1)
        lines = [ln for ln in out.getvalue().splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1)
        obj = json.loads(lines[0])
        self.assertEqual(obj["code"], "E040")
        self.assertEqual(obj["severity"], "error")
        self.assertIn("dollars", obj["message"].lower())
        self.assertIn("shares", obj["message"].lower())

    def test_explain_known_and_unknown_code(self):
        out = io.StringIO()
        with redirect_stdout(out):
            rc = app.main(["explain", "E012"])
        self.assertEqual(rc, 0)
        self.assertIn("E012:", out.getvalue())
        self.assertIn("var total = 5", out.getvalue())

        err = io.StringIO()
        with redirect_stderr(err):
            rc2 = app.main(["explain", "E999"])
        self.assertEqual(rc2, 1)
        self.assertIn("E999", err.getvalue())

    def test_root_exc_launcher_executes(self):
        cmd = (
            [sys.executable, str(ROOT / "bin" / "exc"), "run", "examples/hello.exc"]
            if os.name == "nt"
            else [str(ROOT / "bin" / "exc"), "run", "examples/hello.exc"]
        )
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "Hello from Excession 0.1!")


if __name__ == "__main__":
    unittest.main()

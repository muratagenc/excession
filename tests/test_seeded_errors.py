# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Seeded beginner-error scorecard tests (SCORECARD.md §2, D-012, D-025).

Verifies S-01..S-10 plus 0.1 additions S-11 and S-14 for:
  - expected_code
  - must_mention
  - vocab_ok (no Level-1+ jargon)
  - structured NDJSON diagnostic schema (`to_json_line()`)
  - fix_compiles (applying the diagnostic's TextEdit produces a program that compiles and runs cleanly)
"""
from __future__ import annotations

import json
import unittest

from excession.compiler import run_source
from excession.diagnostics import (
    Diagnostic,
    TextEdit,
    VALID_APPLICABILITIES,
    apply_edits,
    check_vocab_ok,
)

SEEDED_CASES: list[dict] = [
    {
        "id": "S-01",
        "source": "let x = 5\nif x > 3:\n    print x\n",
        "expected_code": "E003",
        "must_mention": ["colon"],
        "auto_fix": True,
        "expected_out": "5",
    },
    {
        "id": "S-02",
        "source": "total = 5\nprint total\n",
        "expected_code": "E012",
        "must_mention": ["var", "let"],
        "auto_fix": True,
        "expected_out": "5",
    },
    {
        "id": "S-03",
        "source": 'let items = []\nif items\n    print "has items"\n',
        "expected_code": "E020",
        "must_mention": ["is_empty"],
        "auto_fix": True,
        "expected_out": "",
    },
    {
        "id": "S-04",
        "source": 'print "a" + 3\n',
        "expected_code": "E021",
        "must_mention": ["text", "number"],
        "auto_fix": True,
        "expected_out": "a3",
    },
    {
        "id": "S-05",
        "source": 'if true\n\tprint "ok"\n',
        "expected_code": "E002",
        "must_mention": ["spaces"],
        "auto_fix": True,
        "expected_out": "ok",
    },
    {
        "id": "S-06",
        "source": "let x = 1\nx = 2\nprint x\n",
        "expected_code": "E011",
        "must_mention": ["let", "var"],
        "auto_fix": True,
        "expected_out": "2",
    },
    {
        "id": "S-07",
        "source": 'let names = ["Ada", "Linus", "Grace"]\nprint names[3]\n',
        "expected_code": "E050",
        "must_mention": ["3 items", "0..2"],
        "auto_fix": True,
        "expected_out": "Grace",
    },
    {
        "id": "S-08",
        "source": "let x = 4\nprint -x\n",
        "expected_code": "E013",
        "must_mention": ["print(-x)"],
        "auto_fix": True,
        "expected_out": "-4",
    },
    {
        "id": "S-09",
        "source": "let d = 0\nprint 10 mod d\n",
        "expected_code": "E031",
        "must_mention": ["zero"],
        "auto_fix": False,
        "manual_fixed": "let d = 0\nif d != 0\n    print 10 mod d\n",
        "expected_out": "",
    },
    {
        "id": "S-10",
        "source": "fn f(a)\n    return a\nprint f(1, 2)\n",
        "expected_code": "E015",
        "must_mention": ["1", "2"],
        "auto_fix": True,
        "expected_out": "1",
    },
    {
        "id": "S-11",
        "source": "let cash = $5\nlet held = 3 shares\nprint cash + held\n",
        "expected_code": "E040",
        "must_mention": ["dollars", "shares"],
        "auto_fix": False,
        "manual_fixed": "let cash = $5\nlet price = $10\nprint cash + price * 3\n",
        "expected_out": "$35.00",
    },
    {
        "id": "S-14",
        "source": "var x = 0\nx = 1 if true if false\nprint x\n",
        "expected_code": "E044",
        "must_mention": ["trailing"],
        "auto_fix": True,
        "expected_out": "0",
    },
]


def _edits_from_json(fix_obj: dict) -> list[TextEdit]:
    return [
        TextEdit(
            file=e["file"],
            line=e["line"],
            col=e["col"],
            end_line=e["end_line"],
            end_col=e["end_col"],
            replacement=e["replacement"],
        )
        for e in fix_obj["edits"]
    ]


class SeededErrorsTests(unittest.TestCase):
    def test_all_seeded_errors_code_mention_vocab_json_and_fix_compiles(self):
        for case in SEEDED_CASES:
            cid = case["id"]
            with self.subTest(seeded=cid):
                res = run_source(case["source"], f"{cid}.exc", capture_stdout=True)
                self.assertFalse(res.ok, f"{cid} should have failed with {case['expected_code']}")
                rendered = res.render_errors("text")
                self.assertNotIn("Traceback", rendered)
                self.assertNotIn(".py", rendered)

                diag: Diagnostic = res.diagnostics[0]
                self.assertEqual(diag.code, case["expected_code"], rendered)

                # Check must_mention against rendered output (message + notes + fixes).
                low = rendered.lower()
                for word in case["must_mention"]:
                    self.assertIn(word.lower(), low, f"{cid}: missing `{word}` in:\n{rendered}")

                # Check vocab_ok (SPEC §7).
                self.assertEqual(check_vocab_ok(diag.message), [], f"{cid} vocab in message: {diag.message}")
                for note in diag.notes:
                    self.assertEqual(check_vocab_ok(note), [], f"{cid} vocab in note: {note}")

                # Check JSONL diagnostic schema (D-025).
                json_line = diag.to_json_line()
                self.assertNotIn("\n", json_line)
                obj = json.loads(json_line)
                for key in ("code", "severity", "message", "spans", "notes", "fixes"):
                    self.assertIn(key, obj)
                self.assertEqual(obj["code"], case["expected_code"])
                self.assertGreaterEqual(len(obj["spans"]), 1)
                self.assertGreaterEqual(len(obj["fixes"]), 1)
                for fx in obj["fixes"]:
                    self.assertIn(fx["applicability"], VALID_APPLICABILITIES)

                # Check fix_compiles (reading edits straight from JSON!).
                if case["auto_fix"]:
                    fix_obj = obj["fixes"][0]
                    self.assertEqual(fix_obj["applicability"], "MachineApplicable", f"{cid} expected MachineApplicable fix")
                    edits = _edits_from_json(fix_obj)
                    self.assertTrue(edits, f"{cid} MachineApplicable fix needs non-empty edits")
                    fixed_src = apply_edits(case["source"], edits)
                else:
                    fixed_src = case["manual_fixed"]

                fixed_res = run_source(fixed_src, f"{cid}_fixed.exc", capture_stdout=True)
                self.assertTrue(fixed_res.ok, f"{cid} fixed code failed:\n{fixed_src}\n{fixed_res.render_errors()}")
                self.assertEqual(fixed_res.stdout.rstrip("\n"), case["expected_out"])


if __name__ == "__main__":
    unittest.main()

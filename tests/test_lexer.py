# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Unit tests for the lossless trivia-preserving lexer (D-024)."""
from __future__ import annotations

import unittest
from pathlib import Path

from excession.diagnostics import ExcessionError, apply_edits
from excession.lexer import lex

ROOT = Path(__file__).resolve().parents[1]


class LexerTests(unittest.TestCase):
    def test_lossless_roundtrip_on_all_examples(self):
        for exc_file in sorted((ROOT / "examples").glob("*.exc")):
            src = exc_file.read_text(encoding="utf-8")
            stream = lex(src, str(exc_file))
            self.assertEqual(
                stream.reconstruct(),
                src,
                f"lossless token reconstruction failed for {exc_file.name}",
            )

    def test_lossless_roundtrip_comments_blank_lines_and_crlf(self):
        src = "# header\r\n\r\nlet x = $19.99  # inline\r\nfor i in 1..<10\r\n    print i\r\n"
        stream = lex(src, "sample.exc")
        self.assertEqual(stream.reconstruct(), src)

    def test_range_and_float_disambiguation(self):
        stream = lex("for i in 1..10\n    print i\nfor j in 1..<5\n    print j\nlet f = 3.14\n")
        kinds = [t.kind for t in stream.significant]
        self.assertIn("DOTDOT", kinds)
        self.assertIn("DOTDOTLT", kinds)
        self.assertIn("FLOAT", kinds)

    def test_tab_indentation_emits_e002_with_fix(self):
        src = "if true\n\tprint \"hi\"\n"
        with self.assertRaises(ExcessionError) as ctx:
            lex(src, "tabs.exc")
        d = ctx.exception.diagnostics[0]
        self.assertEqual(d.code, "E002")
        self.assertIn("spaces", d.message.lower())
        fixed = apply_edits(src, d.fixes[0].edits)
        self.assertEqual(fixed, "if true\n    print \"hi\"\n")
        self.assertEqual(lex(fixed, "tabs.exc").reconstruct(), fixed)

    def test_unterminated_string_emits_e008(self):
        with self.assertRaises(ExcessionError) as ctx:
            lex('print "hello\n', "bad.exc")
        self.assertEqual(ctx.exception.diagnostics[0].code, "E008")

    def test_incomplete_money_emits_e009(self):
        with self.assertRaises(ExcessionError) as ctx:
            lex("let p = $\n", "bad.exc")
        self.assertEqual(ctx.exception.diagnostics[0].code, "E009")

    def test_reserved_words_tagged(self):
        stream = lex("let match = 5\n")
        reserved = [t for t in stream.significant if t.kind == "RESERVED"]
        self.assertEqual([t.text for t in reserved], ["match"])

    def test_reserved_labels_tagged(self):
        stream = lex("let to = 1\nlet x = 5% of $200\n")
        labels = [t.text for t in stream.significant if t.kind == "RESERVED_LABEL"]
        self.assertEqual(labels, ["to", "of"])


if __name__ == "__main__":
    unittest.main()

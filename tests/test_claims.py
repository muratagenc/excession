# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""D-030 credibility gate: no unqualified speed/friendliness superlatives in public docs
without a measured SCORECARD.md §6 row, honest status labels, and Murat Ahmet Genc authorship."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_DOCS = ["README.md", "SPEC.md", "ROADMAP.md", "INSTALL.md"]

# Unqualified marketing claims that require a measured SCORECARD.md §6 row.
SUPERLATIVE = re.compile(
    r"\b(as fast as c(?:/rust)?|fastest language|friendliest language|safest language|"
    r"faster than (?:c|rust|go|julia|python)|friendlier than (?:python|elm|rust))\b",
    re.IGNORECASE,
)
# Contexts that explicitly state a negative, hypothesis, gate, or cite a scorecard row.
ALLOWED_CONTEXT = re.compile(
    r"(no speed|hypothesis|only after|before any|fails on|rejects|without a §6|SCORECARD|H3|RCT|D-030)",
    re.IGNORECASE,
)


class ClaimsGate(unittest.TestCase):
    def test_no_unqualified_superlatives(self):
        hits = []
        for name in PUBLIC_DOCS:
            p = ROOT / name
            for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if SUPERLATIVE.search(line) and not ALLOWED_CONTEXT.search(line):
                    hits.append(f"{name}:{i}: {line.strip()[:100]}")
        self.assertEqual(hits, [], "unqualified superlative without a SCORECARD §6 row (D-030)")

    def test_readme_honest_labels_no_sharedlib_and_authorship(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Murat Ahmet Genc", readme)
        self.assertIn("ROADMAP.md", readme)
        self.assertNotIn("Shared modules used", readme)
        for label in ("shipped", "in progress", "planned"):
            self.assertIn(label, readme, f"README.md Roadmap section must use '{label}' label (D-030)")

    def test_faster_than_c_rows_are_measured(self):
        """D-055 (claude-code-1): every SCORECARD row saying "faster than C" has a date, a CI and n >= 7."""
        rows = [ln for ln in (ROOT / "SCORECARD.md").read_text(encoding="utf-8").splitlines()
                if ln.startswith("| 20") and "faster than c" in ln.lower()]
        self.assertTrue(rows, "native-1 published no faster-than-C row")
        for ln in rows:
            self.assertRegex(ln, r"^\| 20\d\d-\d\d-\d\d \|")
            self.assertRegex(ln, r"\[\d+\.\d+, \d+\.\d+\]")
            n = re.search(r"n=(\d+)", ln)
            self.assertIsNotNone(n, ln)
            self.assertGreaterEqual(int(n.group(1)), 7, ln)
            lo, hi = map(float, re.search(r"\[(\d+\.\d+), (\d+\.\d+)\]", ln).groups())
            self.assertLess(hi, 1.0, f"'faster than C' row whose CI reaches 1: {ln}")


if __name__ == "__main__":
    unittest.main()

# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""native-2 (D-057, D-058): cheaper exact float checks, no region marks in loops that cannot allocate, and the
familiar gcc flags on `exc` / `exc build`. Results stay byte-identical with the bootstrap path."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from excession import native
from excession.__main__ import build_parser, split_gcc_flags
from excession.compiler import run_source

ROOT = Path(__file__).resolve().parents[1]
CC = native.find_cc()
_TMP = tempfile.mkdtemp(prefix="exc-native2-test-")
_OLD: dict[str, str | None] = {}


def setUpModule() -> None:
    for k, v in (("XDG_CACHE_HOME", _TMP), ("EXCESSION_CACHE", "on")):
        _OLD[k] = os.environ.get(k)
        os.environ[k] = v


def tearDownModule() -> None:
    for k, v in _OLD.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    shutil.rmtree(_TMP, ignore_errors=True)


def gen(src: str) -> str:
    c, why = native.generate(src, "t.exc")
    assert c is not None, why
    return c


# Each probe must give the same stdout, ok-flag and diagnostic codes natively as on the bootstrap path.
PROBES = {
    "fdiv_pos_zero": 'let z = 0.0\nprint "a"\nprint 1.0 / z\nprint "b"\n',
    "fdiv_neg_zero": 'let z = -0.0\nprint 1.0 / z\n',
    "fdiv_tiny_ok": 'let z = 0.000000000000000000001\nprint 1.0 / z\nprint 5.0 / -2.0\n',
    "fdiv_in_scalar_fn_loop": ("fn inv(x: Float) -> Float\n    return 1.0 / x\nvar acc = 0.0\nvar x = 3.0\n"
                               "while x > -1.0\n    acc = acc + inv(x)\n    x = x - 1.0\nprint acc\n"),
    "sqrt_values": ('use python "math"\nprint math.sqrt(2.0)\nprint math.sqrt(0.0)\nprint math.sqrt(-0.0)\n'
                    'print math.sqrt(100000000000000000000.0 * 100000000000000000000.0)\n'),
    "sqrt_negative": 'use python "math"\nprint "x"\nlet z: Float = math.sqrt(-0.5)\nprint z\n',
    "scalar_loop_no_marks": ("fn sq(x: Int) -> Int\n    return x * x\nvar t = 0\nvar i = 0\nwhile i < 2000\n"
                             "    let y = sq(i)\n    t = t + y\n    i = i + 1\nprint t\n"),
    "alloc_fn_in_loop": ("fn mk(n: Int) -> Int\n    let xs = [n, n + 1]\n    return xs[1]\nvar t = 0\nvar i = 0\n"
                         "while i < 30000\n    t = t + mk(i)\n    i = i + 1\nprint t\n"),
}


@unittest.skipIf(CC is None, "no C compiler on this machine")
class CheckCostTests(unittest.TestCase):
    def test_probes_identical(self) -> None:
        for name, src in PROBES.items():
            with self.subTest(probe=name):
                py = run_source(src, f"{name}.exc", capture_stdout=True)
                nat = native.prepare(src, f"{name}.exc")
                self.assertIsNotNone(nat.exe, nat.reason)
                nr = native.run_native(nat.exe, src, f"{name}.exc", capture=True)
                self.assertEqual(nr.stdout, py.stdout)
                self.assertEqual(nr.ok, py.ok)
                self.assertEqual([d.code for d in nr.diagnostics], [d.code for d in py.diagnostics])

    def test_sqrt_uses_the_one_compare_check(self) -> None:
        c = gen('use python "math"\nlet r: Float = math.sqrt(2.0)\nprint r\n')
        self.assertIn("xsqrt(", c.split("int main(void)")[1])

    def test_marks_only_where_the_body_can_allocate(self) -> None:
        b2 = gen((ROOT / "bench/b2_spectral.exc").read_text(encoding="utf-8"))
        self.assertNotIn("xmark()", b2)  # scalar inner loops: no arena work per iteration
        self.assertIn("xmark()", gen(PROBES["alloc_fn_in_loop"]))  # callee allocates: keep the release
        b4 = gen((ROOT / "bench/b4_fannkuch.exc").read_text(encoding="utf-8"))
        self.assertEqual(b4.count("xmark()"), 1)  # only the `var perm = perm1` loop

    def test_generated_c_is_clean_under_wall_werror(self) -> None:
        files = sorted((ROOT / "bench").glob("b[1-4]_*.exc")) + sorted((ROOT / "examples").glob("*.exc"))
        with tempfile.TemporaryDirectory() as td:
            for f in files:
                c, _ = native.generate(f.read_text(encoding="utf-8"), f.name)
                if c is None:
                    continue
                cf = Path(td) / "p.c"
                cf.write_text(c, encoding="utf-8")
                p = subprocess.run([CC, "-std=c11", "-O2", "-Wall", "-Werror", "-c", str(cf), "-o", os.devnull],
                                   capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, f"{f.name}: {p.stderr[:800]}")


class GccFlagTests(unittest.TestCase):
    def test_split_table(self) -> None:
        table = [
            (["f.exc", "-O3"], ["f.exc"], "O3", [], False, None),
            (["-O0", "f.exc"], ["f.exc"], "O0", [], False, None),
            (["f.exc", "-Os", "-g"], ["f.exc"], "Os", ["-g"], False, None),
            (["f.exc", "-Ofast"], ["f.exc"], "Ofast", [], False, None),
            (["f.exc", "-march=native", "-mtune=znver3"], ["f.exc"], None, ["-march=native", "-mtune=znver3"],
             False, None),
            (["f.exc", "-Wall", "-Werror", "-v"], ["f.exc"], None, ["-Wall", "-Werror"], True, None),
            (["f.exc", "-j", "4"], ["f.exc"], None, [], False, 4),
            (["f.exc", "-j8", "-o", "out"], ["f.exc", "-o", "out"], None, [], False, 8),
            (["f.exc", "-O", "max"], ["f.exc", "-O", "max"], None, [], False, None),
        ]
        for argv, rest, level, extra, verbose, jobs in table:
            with self.subTest(argv=argv):
                r, g = split_gcc_flags(argv)
                self.assertEqual((r, g["level"], g["extra"], g["verbose"], g["jobs"]),
                                 (rest, level, extra, verbose, jobs))

    def test_bad_values_are_refused(self) -> None:
        for argv in (["f.exc", "-march=x;rm"], ["f.exc", "-j", "0"], ["f.exc", "-j"]):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                split_gcc_flags(argv)

    def test_cc_flags_meanings(self) -> None:
        self.assertIn("-O3", native.cc_flags("O3"))
        self.assertNotIn("-march=native", native.cc_flags("O3"))
        self.assertIn("-Os", native.cc_flags("Os"))
        self.assertIn("-Ofast", native.cc_flags("Ofast"))  # opt-in, documented, the only unsafe one
        self.assertEqual(native.cc_flags("default"), native.cc_flags("O2"))
        w = native.cc_flags("O2", ["-Wall", "-Werror"])
        self.assertNotIn("-w", w)
        self.assertIn("-Werror", w)
        self.assertIn("-ffp-contract=off", w)
        m = native.cc_flags("max", ["-march=x86-64-v3"])
        self.assertEqual([f for f in m if f.startswith("-march=")], ["-march=x86-64-v3"])
        self.assertNotEqual(native.native_key("p", "f", "cc", "O2"), native.native_key("p", "f", "cc", "O2", True, ["-g"]))

    def test_help_says_exc(self) -> None:
        h = build_parser().format_help()
        self.assertTrue(h.startswith("usage: exc "), h[:80])
        self.assertNotRegex(h, r"\bexcession \[|usage: excession")
        self.assertIn("-Ofast", h)

    @unittest.skipIf(CC is None, "no C compiler on this machine")
    def test_cli_all_flags_both_forms(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for lvl in ("-O0", "-O1", "-O2", "-O3", "-Os"):
                r = subprocess.run([sys.executable, "-m", "excession", "examples/fizzbuzz.exc", lvl, "-g", "-Wall",
                                    "-Werror", "-march=native", "-j", "2", "-v"],
                                   cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                want = (ROOT / "examples/fizzbuzz.expected.txt").read_text(encoding="utf-8").split("\n", 1)[1]
                self.assertEqual(r.stdout, want)
                self.assertIn("native program", r.stderr)
            out = Path(td) / ("hello" + native.exe_suffix())
            for form in (["examples/hello.exc", "-o", str(out), "-O3"],
                         ["build", "examples/hello.exc", "-o", str(out), "-Os", "-Wall"]):
                out.unlink(missing_ok=True)
                r = subprocess.run([sys.executable, "-m", "excession", *form], cwd=ROOT, capture_output=True,
                                   text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("Hello", r.stdout)  # -o builds, it does not run
                self.assertEqual(subprocess.run([str(out)], capture_output=True, text=True).stdout,
                                 "Hello from Excession 0.1!\n")
            r = subprocess.run([sys.executable, "-m", "excession", "examples/hello.exc", "-Ofast"], cwd=ROOT,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("-Ofast", r.stderr)
            self.assertIn("last digits", r.stderr)


# native-2b (D-059): shared constant records and one-block records. Each probe must match the bootstrap path; the
# mutating ones must also switch sharing off for that record type (checked in SharedRecordTests).
NODE = "record Node\n    kids: List[Node]\n"
PT = "record Pt\n    x: Int\n    y: Float\n    tag: Str\n    on: Bool\n"
LEAF = "fn leaf() -> Node\n    return Node(kids: [])\n"
PROBES_B = {
    "shared_leaf_tree": (NODE + "fn make(d: Int) -> Node\n    if d == 0\n        return Node(kids: [])\n"
                         "    return Node(kids: [make(d - 1), make(d - 1)])\n"
                         "fn check(n: Node) -> Int\n    if n.kids.length() == 0\n        return 1\n"
                         "    return 1 + check(n.kids[0]) + check(n.kids[1])\nprint check(make(6))\n"
                         "print make(1)\nprint make(0)\n"),
    "mutate_via_append": (NODE + LEAF + "var a = leaf()\na.kids.append(leaf())\nlet b = leaf()\n"
                          "print a.kids.length()\nprint b.kids.length()\n"),
    "mutate_via_field": (NODE + LEAF + "var a = leaf()\na.kids = [leaf(), leaf()]\nlet b = leaf()\n"
                         "print a.kids.length()\nprint b.kids.length()\n"),
    "mutate_via_list_elem": (NODE + LEAF + "var xs = [leaf(), leaf()]\nxs[0].kids.append(leaf())\n"
                             "print xs[0].kids.length()\nprint xs[1].kids.length()\nprint leaf().kids.length()\n"),
    "mutate_in_fn": (NODE + LEAF + "fn grow(n: Node) -> Node\n    var m = n\n    m.kids.append(leaf())\n"
                     "    return m\nlet g = grow(leaf())\nprint g.kids.length()\nprint leaf().kids.length()\n"),
    "scalar_literal_record": (PT + "fn origin() -> Pt\n    return Pt(x: 0, y: 2.5, tag: \"o\", on: true)\n"
                              "let a = origin()\nlet b = origin()\nprint a\nprint b.y\nprint a.tag\n"),
    "scalar_record_field_assign": (PT + "fn origin() -> Pt\n    return Pt(x: 0, y: 0.5, tag: \"o\", on: false)\n"
                                   "var a = origin()\na.x = 7\nprint a\nprint origin()\n"),
    "fused_list_grows": ("record Bag\n    xs: List[Int]\n    ys: List[Float]\n    n: Int\n"
                         "var b = Bag(xs: [1, 2], ys: [], n: 3)\nvar i = 0\nwhile i < 40\n"
                         "    b.xs.append(i)\n    b.ys.append(0.25)\n    i = i + 1\n"
                         "print b.xs.length()\nprint b.xs[41]\nprint b.ys[39]\nprint b.n\n"
                         "let c = Bag(xs: [b.n, b.n * 2], ys: [1.5], n: 0)\nprint c\n"),
    "fused_list_bad_index": ("record Bag\n    xs: List[Int]\nlet b = Bag(xs: [1, 2])\nprint \"a\"\nprint b.xs[2]\n"),
}


@unittest.skipIf(CC is None, "no C compiler on this machine")
class SharedRecordTests(unittest.TestCase):
    def test_probes_identical(self) -> None:
        for name, src in PROBES_B.items():
            with self.subTest(probe=name):
                py = run_source(src, f"{name}.exc", capture_stdout=True)
                nat = native.prepare(src, f"{name}.exc")
                self.assertIsNotNone(nat.exe, nat.reason)
                nr = native.run_native(nat.exe, src, f"{name}.exc", capture=True)
                self.assertEqual(nr.stdout, py.stdout)
                self.assertEqual(nr.ok, py.ok)
                self.assertEqual([d.code for d in nr.diagnostics], [d.code for d in py.diagnostics])

    def test_sharing_only_for_records_never_changed_in_place(self) -> None:
        self.assertIn("static R_Node XK", gen(PROBES_B["shared_leaf_tree"]))
        self.assertIn("static R_Pt XK", gen(PROBES_B["scalar_literal_record"]))
        for name in ("mutate_via_append", "mutate_via_field", "mutate_via_list_elem", "mutate_in_fn",
                     "scalar_record_field_assign"):
            with self.subTest(probe=name):
                self.assertNotRegex(gen(PROBES_B[name]), r"static R_\w+ XK")

    def test_b3_one_block_per_node_and_release_kept(self) -> None:
        b3 = gen((ROOT / "bench/b3_binary_trees.exc").read_text(encoding="utf-8"))
        make = b3.split("static R_Node * f_make(int64_t v_d) {", 1)[1].split("\n}\n", 1)[0]
        self.assertEqual(make.count("xalloc("), 1)
        self.assertNotIn("xl_new(", make)
        self.assertIn("xmark()", b3)  # each iteration's trees are still released in O(1)


if __name__ == "__main__":
    unittest.main()

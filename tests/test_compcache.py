# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""D-051 compile cache: one miss test per key part, corrupt/unsafe fallbacks, identical output cold/warm/off."""
import importlib.util
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import excession
from excession import compcache, compiler
from excession.compiler import run_source

ROOT = Path(__file__).resolve().parent.parent
PROG = 'var x = 2\nprint "x is {x * 21}"\n'


class CacheTestBase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        env = {"EXCESSION_CACHE": "on", "EXCESSION_CACHE_DIR": str(self.tmp / "c"), "EXCESSION_CONFIG_DIR": str(self.tmp / "cfg")}
        self._env = mock.patch.dict(os.environ, env)
        self._env.start()
        self.cdir = self.tmp / "c" / "compile"

    def tearDown(self):
        self._env.stop()
        self._tmp.cleanup()

    def entries(self):
        return sorted(self.cdir.glob("*.bin")) if self.cdir.exists() else []


class KeyTest(unittest.TestCase):
    def test_every_key_part_changes_the_key(self):
        base = compcache.cache_key(PROG, "a.exc", fingerprint="f0")
        variants = {
            "source": compcache.cache_key(PROG + "\n", "a.exc", fingerprint="f0"),
            "path": compcache.cache_key(PROG, "b/a.exc", fingerprint="f0"),
            "checks": compcache.cache_key(PROG, "a.exc", fingerprint="f0", checks="off"),
            "compiler": compcache.cache_key(PROG, "a.exc", fingerprint="f1"),
        }
        with mock.patch.object(excession, "__version__", "9.9.9"):
            variants["version"] = compcache.cache_key(PROG, "a.exc", fingerprint="f0")
        with mock.patch.object(importlib.util, "MAGIC_NUMBER", b"\x00\x00\r\n"):
            variants["python magic"] = compcache.cache_key(PROG, "a.exc", fingerprint="f0")
        with mock.patch.object(compcache.sys.implementation, "cache_tag", "other-99"):
            variants["cache tag"] = compcache.cache_key(PROG, "a.exc", fingerprint="f0")
        for part, key in variants.items():
            with self.subTest(part=part):
                self.assertNotEqual(key, base)

    def test_default_folder_matches_the_one_tune_checks(self):
        from excession import tune

        for system, env in (("linux", {"XDG_CACHE_HOME": "/x"}), ("linux", {}), ("windows", {"LOCALAPPDATA": "C:/L"})):
            with self.subTest(system=system, env=env):
                self.assertEqual(str(compcache.default_cache_root(env, system)), str(Path(tune._cache_dir(env, system))))

    def test_fingerprint_covers_compiler_sources(self):
        self.assertIn("codegen", compcache._COMPILER_FILES)
        self.assertIn("runtime", compcache._COMPILER_FILES)
        self.assertEqual(len(compcache.compiler_fingerprint()), 64)


class CacheBehaviourTest(CacheTestBase):
    def test_warm_run_skips_the_compiler_and_prints_the_same(self):
        cold = run_source(PROG, "a.exc", capture_stdout=True, cache=True)
        self.assertEqual(len(self.entries()), 1)
        with mock.patch.object(compiler, "check_source", side_effect=AssertionError("compiler ran on a hit")):
            warm = run_source(PROG, "a.exc", capture_stdout=True, cache=True)
        self.assertEqual((cold.ok, cold.stdout), (True, "x is 42\n"))
        self.assertEqual((warm.ok, warm.stdout), (cold.ok, cold.stdout))

    def test_changed_source_or_path_recompiles(self):
        run_source(PROG, "a.exc", capture_stdout=True, cache=True)
        r = run_source(PROG.replace("21", "20"), "a.exc", capture_stdout=True, cache=True)
        self.assertEqual(r.stdout, "x is 40\n")
        bad = "var xs = [1]\nprint xs[3]\n"
        run_source(bad, "one.exc", cache=True)  # runtime error: code is cached, error comes at run time
        r2 = run_source(bad, "two.exc", cache=True)
        self.assertEqual(r2.diagnostics[0].spans[0].file, "two.exc")

    def test_failing_check_is_never_stored(self):
        r = run_source("let x = 1\nx = 2\n", "e.exc", cache=True)
        self.assertFalse(r.ok)
        self.assertEqual(self.entries(), [])
        r2 = run_source("let x = 1\nx = 2\n", "e.exc", cache=True)
        self.assertEqual([d.code for d in r2.diagnostics], [d.code for d in r.diagnostics])

    def test_corrupt_or_truncated_entry_falls_back(self):
        run_source(PROG, "a.exc", capture_stdout=True, cache=True)
        (entry,) = self.entries()
        for junk in (b"", b"garbage", compcache.FORMAT + b"\x00\x01", entry.read_bytes()[:-5]):
            with self.subTest(junk=junk[:12]):
                entry.write_bytes(junk)
                self.assertEqual(run_source(PROG, "a.exc", capture_stdout=True, cache=True).stdout, "x is 42\n")

    @unittest.skipUnless(os.name == "posix", "owner/mode check is POSIX-only")
    def test_unsafe_folder_disables_cache(self):
        self.assertIsNotNone(compcache.cache_dir())
        os.chmod(self.cdir, 0o777)
        self.assertIsNone(compcache.cache_dir())
        self.assertEqual(run_source(PROG, "a.exc", capture_stdout=True, cache=True).stdout, "x is 42\n")
        self.assertTrue(stat.S_IMODE(os.stat(self.cdir).st_mode) & 0o022)

    def test_off_switch(self):
        for v in ("off", "0", "no", "false", "OFF"):
            with self.subTest(v=v), mock.patch.dict(os.environ, {"EXCESSION_CACHE": v}):
                self.assertIsNone(compcache.cache_dir())

    def test_examples_identical_off_cold_warm(self):
        for gai in sorted((ROOT / "examples").glob("*.exc")):
            with self.subTest(example=gai.name):
                src = gai.read_text(encoding="utf-8")
                outs = []
                for use_cache in (False, True, True):  # off, cold, warm
                    r = run_source(src, str(gai), capture_stdout=True, cache=use_cache)
                    outs.append((r.ok, r.stdout, r.render_errors()))
                self.assertEqual(outs[0], outs[1])
                self.assertEqual(outs[0], outs[2])


if __name__ == "__main__":
    unittest.main()

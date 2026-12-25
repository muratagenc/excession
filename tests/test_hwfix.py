# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""hw-fix-1 (D-053): failing-first tests for the 8 fixes ordered by gov-1 ruling A."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from excession.settings import load_settings, tune_files, user_keys
from excession import tune as tune_mod
from excession.tune import build_suggestions, gather_facts, run_tune, write_tune_file
from tests.test_tune import _args, _snapshot, _tenv

ROOT = Path(__file__).resolve().parent.parent
FP_A = "sha256:" + "a" * 64
FP_B = "sha256:" + "b" * 64


class _Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name)
        self.cfg = self.home / "cfg" / "excession"
        self.cache = self.home / "cache"

    def tearDown(self):
        self._tmp.cleanup()


def _hint_child(cfg: Path, cache: Path, extra: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """Run `exc run hello.exc` in a child whose stdin/stderr claim to be TTYs; report tune import."""
    code = (
        "import sys, io\n"
        "class T(io.StringIO):\n"
        "    def isatty(self): return True\n"
        "sys.stdin = T(); err = T(); real_err = sys.stderr; sys.stderr = err\n"
        "from excession.__main__ import main\n"
        f"rc = main(['run', {str(ROOT / 'examples' / 'hello.exc')!r}])\n"
        "sys.stderr = real_err\n"
        "print('RC', rc); print('TUNE', 'excession.tune' in sys.modules); print('ERR', repr(err.getvalue()))\n"
    )
    env = {k: v for k, v in os.environ.items() if k not in ("CI", "EXCESSION_TUNE", "EXCESSION_CACHE_DIR")}
    env.update(PYTHONPATH=str(ROOT), XDG_CONFIG_HOME=str(cfg.parent), XDG_CACHE_HOME=str(cache),
               EXCESSION_CACHE="off")
    env.pop("EXCESSION_CONFIG_DIR", None)
    if os.name == "nt":  # Windows ignores XDG_*: point the same folders through the Windows variables
        env.update(APPDATA=str(cfg.parent), EXCESSION_CACHE_DIR=str(cache / "excession"))
    env.update(extra or {})
    return subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=60)


class HintMarkerTests(_Tmp):
    # item 1: marker lives in the cache dir; config dir untouched (not even created)
    def test_marker_in_cache_dir_and_config_not_created(self):
        p = _hint_child(self.cfg, self.cache)
        self.assertIn("RC 0", p.stdout, p.stderr)
        self.assertIn("exc tune", p.stdout)  # the tip was shown once
        self.assertFalse(self.cfg.exists(), "config dir must not be created by the hint")
        self.assertTrue((self.cache / "excession" / ".tune-hint-shown").exists())
        p2 = _hint_child(self.cfg, self.cache)
        self.assertNotIn("tip:", p2.stdout)

    def test_existing_config_dir_byte_identical(self):
        self.cfg.mkdir(parents=True)
        (self.cfg / "settings.json").write_text('{"gpu": "off"}\n')
        before = _snapshot(self.cfg)
        _hint_child(self.cfg, self.cache)
        self.assertEqual(_snapshot(self.cfg), before)

    def test_unwritable_cache_does_not_break_run(self):
        self.cache.write_text("a file, not a folder")
        p = _hint_child(self.cfg, self.cache)
        self.assertIn("RC 0", p.stdout, p.stderr)

    # item 2: with the marker present, `run` never imports excession.tune
    def test_marker_present_skips_tune_import(self):
        (self.cache / "excession").mkdir(parents=True)
        (self.cache / "excession" / ".tune-hint-shown").write_text("x")
        p = _hint_child(self.cfg, self.cache)
        self.assertIn("RC 0", p.stdout, p.stderr)
        self.assertIn("TUNE False", p.stdout)

    def test_ci_skips_tune_import(self):
        p = _hint_child(self.cfg, self.cache, {"CI": "true"})
        self.assertIn("TUNE False", p.stdout)
        p = _hint_child(self.cfg, self.cache, {"CI": "false"})
        self.assertIn("tip:", p.stdout)  # CI=false is not CI (item 4)

    # D-053 follow-up (gemini-carbon): a user who tuned at install never sees the tip, so the marker must
    # still get written once; otherwise every interactive run imports excession.tune (~12 ms)
    def test_tune_files_present_writes_marker_once(self):
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        before = _snapshot(self.cfg)
        p = _hint_child(self.cfg, self.cache)
        self.assertIn("RC 0", p.stdout, p.stderr)
        self.assertNotIn("tip:", p.stdout)  # already tuned: no tip
        self.assertTrue((self.cache / "excession" / ".tune-hint-shown").exists())
        p2 = _hint_child(self.cfg, self.cache)
        self.assertIn("TUNE False", p2.stdout)
        self.assertEqual(_snapshot(self.cfg), before)


class JsonTests(_Tmp):
    # item 3: --json never writes, whatever EXCESSION_TUNE / --yes say
    def test_json_never_writes(self):
        for env in ({}, {"EXCESSION_TUNE": "yes"}, {"EXCESSION_TUNE": "1"}, {"EXCESSION_TUNE": "no"}):
            for yes in (False, True):
                with self.subTest(env=env, yes=yes):
                    tenv, out = _tenv(self.cfg, affinity=4, extra_env=env)
                    self.assertEqual(run_tune(_args(json=True, yes=yes), tenv), 0)
                    self.assertEqual(json.loads(out[-1])["written"], None)
                    self.assertEqual(tune_files(self.cfg), [])

    def test_json_error_path_is_valid_json_and_nonzero(self):
        args = _args(json=True)
        buf = io.StringIO()
        with mock.patch.object(tune_mod, "run_tune", side_effect=RuntimeError("boom")), \
                mock.patch("sys.stdout", buf):
            rc = tune_mod.main_tune(args)
        self.assertNotEqual(rc, 0)
        doc = json.loads(buf.getvalue())
        self.assertIn("boom", doc["error"])
        self.assertIsNone(doc["written"])

    def test_json_undo_refuses_and_show_is_json(self):
        tenv, out = _tenv(self.cfg, affinity=4)
        run_tune(_args(yes=True), tenv)
        before = tune_files(self.cfg)
        tenv, out = _tenv(self.cfg, affinity=4)
        self.assertNotEqual(run_tune(_args(json=True, undo=True), tenv), 0)
        self.assertIn("error", json.loads(out[-1]))
        self.assertEqual(tune_files(self.cfg), before)
        tenv, out = _tenv(self.cfg, affinity=4)
        self.assertEqual(run_tune(_args(json=True, show=True), tenv), 0)
        self.assertEqual(json.loads(out[-1])["settings"]["workers"], 4)


class CiTests(_Tmp):
    # item 4: CI counts only if not in {"", "0", "false", "no"} (case- and space-insensitive)
    def test_ci_values(self):
        not_ci = ("", "0", "false", "no", "False", "NO", " 0 ", " ")
        is_ci = ("1", "true", "yes", "TRUE", "github")
        for val in not_ci + is_ci:
            with self.subTest(CI=val):
                tenv, out = _tenv(self.cfg, tty=True, affinity=4, answers=("n",), extra_env={"CI": val})
                run_tune(_args(), tenv)
                asked = any(s.startswith("Apply ") for s in out)
                self.assertEqual(asked, val in not_ci)

    @unittest.skipIf(os.name == "nt", "POSIX installer")
    def test_install_sh_ci_check(self):
        text = (ROOT / "install.sh").read_text()
        self.assertNotIn('[ -z "${CI:-}" ]', text)


class PartialWriteTests(_Tmp):
    # item 5: a failed write leaves no half file and says so
    def test_write_error_removes_half_file(self):
        real_open = open

        class Boom:
            def __init__(self, fh): self.fh = fh
            def __enter__(self): return self
            def __exit__(self, *a): self.fh.close(); return False
            def write(self, s): self.fh.write(s[:10]); self.fh.flush(); raise OSError(28, "No space left on device")

        def fake_open(path, mode="r", *a, **kw):
            fh = real_open(path, mode, *a, **kw)
            return Boom(fh) if "x" in mode else fh

        with mock.patch("builtins.open", fake_open):
            with self.assertRaises(OSError) as cm:
                write_tune_file(self.cfg, {"workers": 2})
        self.assertIn("removed", str(cm.exception))
        self.assertEqual(list(self.cfg.glob("tune-*")), [])

    def test_run_reports_failed_save_nonzero(self):
        tenv, out = _tenv(self.cfg, affinity=4)
        with mock.patch.object(tune_mod, "write_tune_file", side_effect=OSError("disk full; removed the half file")):
            rc = run_tune(_args(yes=True), tenv)
        self.assertNotEqual(rc, 0)
        self.assertTrue(any("removed" in s for s in out), out)


def _tune(folder: Path, num: int, settings: dict, fp: str | None) -> None:
    from excession.settings import CREATED_BY, SETTINGS_SCHEMA, checksum
    folder.mkdir(parents=True, exist_ok=True)
    body = {"schema_version": SETTINGS_SCHEMA, "created_by": CREATED_BY, "settings": settings}
    if fp is not None:
        body["hardware_fingerprint"] = fp
    body["checksum"] = checksum(body)
    (folder / f"tune-{num:04d}.json").write_text(json.dumps(body))


class FingerprintTests(_Tmp):
    # item 6: fingerprint recorded; mismatch stops applying; all tune files merge, newest wins per key
    def test_written_file_records_fingerprint(self):
        tenv, _ = _tenv(self.cfg, affinity=4)
        run_tune(_args(yes=True), tenv)
        data = json.loads(tune_files(self.cfg)[0][1].read_text())
        self.assertEqual(data["hardware_fingerprint"], gather_facts(tenv)["profile"]["fingerprint"])
        self.assertEqual(load_settings({}, self.cfg, fingerprint=data["hardware_fingerprint"])[0]["workers"], 4)

    def test_mismatch_does_not_apply(self):
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        vals, src, warns = load_settings({}, self.cfg, fingerprint=FP_B)
        self.assertIsNone(vals["workers"])
        self.assertTrue(any("different hardware" in w for w in warns), warns)
        self.assertEqual(load_settings({}, self.cfg, fingerprint=FP_A)[0]["workers"], 3)

    def test_runtime_uses_hw_json_fingerprint_without_probing(self):
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        (self.cfg / "hw.json").write_text(json.dumps({"fingerprint": FP_B}))
        with mock.patch("excession.hwprofile.detect_hardware", side_effect=AssertionError("probed")):
            self.assertIsNone(load_settings({}, self.cfg)[0]["workers"])
        (self.cfg / "hw.json").write_text(json.dumps({"fingerprint": FP_A}))
        self.assertEqual(load_settings({}, self.cfg)[0]["workers"], 3)

    def test_unknown_current_fingerprint_applies_and_old_file_without_fp_is_ignored(self):
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        self.assertEqual(load_settings({}, self.cfg)[0]["workers"], 3)  # no hw.json: unknown, never "changed"
        _tune(self.cfg, 2, {"workers": 5}, None)
        vals, _, warns = load_settings({}, self.cfg, fingerprint=FP_A)
        self.assertEqual(vals["workers"], 3)
        self.assertTrue(any("tune-0002.json" in w for w in warns), warns)

    def test_key_a_then_key_b_merge_newest_wins(self):
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        _tune(self.cfg, 2, {"gpu": "off"}, FP_A)
        vals, src, _ = load_settings({}, self.cfg, fingerprint=FP_A)
        self.assertEqual((vals["workers"], vals["gpu"]), (3, "off"))
        self.assertEqual((src["workers"], src["gpu"]), ("tune-0001.json", "tune-0002.json"))
        _tune(self.cfg, 3, {"workers": 6}, FP_A)
        _tune(self.cfg, 4, {"workers": 9}, FP_B)  # newest but other hardware: leaks nothing
        vals, src, _ = load_settings({}, self.cfg, fingerprint=FP_A)
        self.assertEqual((vals["workers"], src["workers"]), (6, "tune-0003.json"))

    def test_newest_is_file_number_not_mtime(self):
        # D-053 Disputed 3: a copied/restored file with an older mtime keeps its rank
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        _tune(self.cfg, 2, {"workers": 5}, FP_A)
        os.utime(self.cfg / "tune-0001.json", (2_000_000_000, 2_000_000_000))
        os.utime(self.cfg / "tune-0002.json", (1_000_000_000, 1_000_000_000))
        vals, src, _ = load_settings({}, self.cfg, fingerprint=FP_A)
        self.assertEqual((vals["workers"], src["workers"]), (5, "tune-0002.json"))

    def test_user_caps_win_and_env_counts_as_user(self):
        _tune(self.cfg, 1, {"workers": 3}, FP_A)
        (self.cfg / "settings.json").write_text('{"workers": 2}')
        self.assertEqual(load_settings({}, self.cfg, fingerprint=FP_A)[0]["workers"], 2)
        self.assertEqual(load_settings({"EXCESSION_WORKERS": "7"}, self.cfg, fingerprint=FP_A)[0]["workers"], 7)
        (self.cfg / "settings.json").unlink()
        self.assertIn("workers", user_keys(self.cfg, {"EXCESSION_WORKERS": "2"}))
        tenv, _ = _tenv(self.cfg, affinity=8, extra_env={"EXCESSION_WORKERS": "2"})
        run_tune(_args(yes=True), tenv)
        self.assertEqual([p.name for _, p in tune_files(self.cfg)], ["tune-0001.json"])  # nothing new offered


@unittest.skipIf(os.name == "nt", "POSIX installer")
class InstallGuardTests(_Tmp):
    # item 7: install.sh deletes only a folder that holds excession/__init__.py; otherwise refuses
    def _install(self, data: Path) -> subprocess.CompletedProcess:
        env = {"HOME": str(self.home), "PATH": os.environ.get("PATH", ""), "EXCESSION_DATA_DIR": str(data),
               "EXCESSION_BIN_DIR": str(self.home / "bin"), "XDG_CONFIG_HOME": str(self.home / "cfg"),
               "XDG_CACHE_HOME": str(self.cache), "EXCESSION_SOURCE_DIR": str(ROOT), "EXCESSION_TUNE": "no"}
        return subprocess.run(["sh", str(ROOT / "install.sh")], cwd=str(ROOT), env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=180, start_new_session=True)

    def test_refuses_folder_with_user_files(self):
        data = self.home / "mine"
        (data / "excession").mkdir(parents=True)
        (data / "excession" / "notes.txt").write_text("keep me")
        (data / "user.txt").write_text("keep me too")
        p = self._install(data)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("Refusing", p.stdout + p.stderr)
        self.assertEqual((data / "excession" / "notes.txt").read_text(), "keep me")
        self.assertEqual(sorted(x.name for x in data.iterdir()), ["excession", "user.txt"])
        self.assertFalse((self.home / "bin").exists())

    def test_refuses_non_empty_folder_without_excession(self):
        data = self.home / "docs"
        data.mkdir()
        (data / "LICENSE").write_text("my own license")
        p = self._install(data)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual((data / "LICENSE").read_text(), "my own license")

    def test_upgrade_over_real_install_still_works(self):
        data = self.home / "data"
        (data / "excession").mkdir(parents=True)
        (data / "excession" / "__init__.py").write_text("# old excession\n")
        (data / "excession" / "stale.py").write_text("x")
        p = self._install(data)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse((data / "excession" / "stale.py").exists())
        self.assertTrue((data / "excession" / "tune.py").exists())


@unittest.skipIf(os.name == "nt", "POSIX uninstaller")
class UninstallGuardTests(_Tmp):
    # D-053 Disputed 5: uninstall.sh deletes the data folder only if it holds excession/__init__.py
    def _uninstall(self, data: Path) -> subprocess.CompletedProcess:
        env = {"HOME": str(self.home), "PATH": os.environ.get("PATH", ""), "EXCESSION_DATA_DIR": str(data),
               "EXCESSION_BIN_DIR": str(self.home / "bin"), "XDG_CONFIG_HOME": str(self.home / "cfg"),
               "XDG_DATA_HOME": str(self.home / "share")}
        return subprocess.run(["sh", str(ROOT / "uninstall.sh")], cwd=str(self.home), env=env,
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)

    def test_refuses_folder_with_user_file(self):
        data = self.home / "mine"
        data.mkdir()
        (data / "user.txt").write_text("keep me")
        p = self._uninstall(data)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("Refusing", p.stdout + p.stderr)
        self.assertEqual((data / "user.txt").read_text(), "keep me")

    def test_removes_real_install(self):
        data = self.home / "data"
        (data / "excession").mkdir(parents=True)
        (data / "excession" / "__init__.py").write_text("# excession\n")
        (data / "examples").mkdir()
        p = self._uninstall(data)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertFalse(data.exists())

    def test_missing_folder_is_fine(self):
        p = self._uninstall(self.home / "nothing-here")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


class GpuTests(_Tmp):
    # item 8: `which` finds an absolute nvidia-smi, so the driver-present branch really runs
    def test_nvidia_driver_present_not_vacuous(self):
        nvidia = lambda c, t: "NVIDIA RTX 4090, 550.1, 24564\n" if "nvidia-smi" in c[0] else None
        tenv, _ = _tenv(self.cfg, run=nvidia)
        tenv.probe.which = lambda n: "/usr/bin/nvidia-smi" if n == "nvidia-smi" else None
        facts = gather_facts(tenv)
        ids = {i["id"] for i in build_suggestions(facts, {"workers": None}, set())}
        self.assertTrue(facts["nvidia_smi"])
        self.assertEqual([g["vendor"] for g in facts["profile"]["gpus"]], ["NVIDIA"])
        self.assertIn("gpu-later", ids)
        self.assertNotIn("gpu-nvidia-driver", ids)


class RunTestsScriptTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "bash script")
    def test_script_fails_on_failing_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "tests"
            t.mkdir()
            (t / "__init__.py").write_text("")
            (t / "test_x.py").write_text("import unittest\nclass T(unittest.TestCase):\n"
                                         "    def test_a(self): self.assertEqual(1, 2)\n")
            p = subprocess.run(["bash", str(ROOT / "tools" / "run-tests.sh")], cwd=tmp, capture_output=True,
                               text=True, timeout=60)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("tests: 1", p.stdout)
            (t / "test_x.py").write_text("import unittest\n")
            p = subprocess.run(["bash", str(ROOT / "tools" / "run-tests.sh")], cwd=tmp, capture_output=True,
                               text=True, timeout=60)
            self.assertNotEqual(p.returncode, 0)  # 0 tests ran is a failure


if __name__ == "__main__":
    unittest.main()

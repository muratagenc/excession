# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Compile cache for `exc run` (perf-1, D-051): skip lex/parse/check/codegen when nothing changed.

What is stored: `marshal` bytes of the compiled Python code object of a program that passed every check.
Failing programs are never stored, so diagnostics are always produced fresh.

Key (sha256 over all of these; any change is a miss):
  source text, the file path as given (it is baked into the code for error locations), exc version,
  a hash of the compiler's own source files (catches edits during development, not only releases),
  `importlib.util.MAGIC_NUMBER` + `sys.implementation.cache_tag` (marshal is not stable across Pythons),
  and the check mode.
Where: `cache_dir` setting / `EXCESSION_CACHE_DIR` (D-049), else the user cache folder, subfolder `compile`.
The folder must be owned by the current user and not writable by group/others (POSIX), otherwise the cache is
off for that run: loading a cached file means running it. Writes are atomic (temp file + `os.replace`).
Any read problem (truncated, corrupt, wrong header) falls back to a normal compile.
`EXCESSION_CACHE=off` (or 0/no/false) turns it off; the test suite and the cold-compile benchmark use that.
"""
from __future__ import annotations

import functools
import hashlib
import importlib.util
import marshal
import os
import platform
import sys
import types
from pathlib import Path
from typing import Mapping

FORMAT = b"excession-compile-cache-1\n"
_COMPILER_FILES = ("ast_nodes", "cgen", "checker", "codegen", "compcache", "compiler", "diagnostics", "lexer",
                   "money", "native", "parser", "runtime")
_OFF = ("0", "off", "no", "false")


@functools.lru_cache(maxsize=1)
def compiler_fingerprint() -> str:
    h = hashlib.sha256()
    here = Path(__file__).resolve().parent
    try:
        for name in _COMPILER_FILES:
            h.update(name.encode())
            h.update((here / f"{name}.py").read_bytes())
    except OSError:
        # Standalone binaries (PyInstaller) ship no .py sources: key on the executable itself instead.
        exe = Path(sys.executable)
        st = exe.stat()
        h = hashlib.sha256(b"frozen\0" + str(exe).encode() + b"\0" + f"{st.st_size}:{st.st_mtime_ns}".encode())
    return h.hexdigest()


def cache_key(source: str, file: str, *, checks: str = "on", fingerprint: str | None = None) -> str:
    from excession import __version__

    h = hashlib.sha256(FORMAT)
    for part in (__version__, fingerprint or compiler_fingerprint(), sys.implementation.cache_tag or "", checks,
                 file):
        h.update(part.encode("utf-8") + b"\0")
    h.update(importlib.util.MAGIC_NUMBER)
    h.update(source.encode("utf-8"))
    return h.hexdigest()


def default_cache_root(env_vars: Mapping[str, str] | None = None, system: str | None = None) -> Path:
    """Same folder `exc tune` checks for free space (tune._cache_dir), so the two never disagree."""
    vars_map = os.environ if env_vars is None else env_vars
    if (system or platform.system()).lower() == "windows":
        base = vars_map.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "excession" / "cache"
    return Path(vars_map.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")) / "excession"


def cache_dir(env_vars: Mapping[str, str] | None = None) -> Path | None:
    """The folder to use, or None when the cache is off or the folder is not safe."""
    vars_map = os.environ if env_vars is None else env_vars
    if vars_map.get("EXCESSION_CACHE", "").strip().lower() in _OFF:
        return None
    try:
        from excession.settings import load_settings

        settings, _src, _warn = load_settings(vars_map)
        root = Path(settings["cache_dir"]) if settings.get("cache_dir") else default_cache_root(vars_map)
        d = root / "compile"
        d.mkdir(mode=0o700, parents=True, exist_ok=True)
        return d if _is_private(d) else None
    except OSError:
        return None


def _is_private(d: Path) -> bool:
    if os.name != "posix":
        return d.is_dir()
    st = d.stat()
    return d.is_dir() and st.st_uid == os.getuid() and not (st.st_mode & 0o022)


def load(key: str, d: Path) -> types.CodeType | None:
    try:
        data = (d / f"{key}.bin").read_bytes()
        if not data.startswith(FORMAT):
            return None
        code = marshal.loads(data[len(FORMAT):])
        return code if isinstance(code, types.CodeType) else None
    except (OSError, ValueError, EOFError, TypeError):
        return None


def store(key: str, d: Path, code: types.CodeType) -> None:
    tmp = d / f".{key}.{os.getpid()}.tmp"
    try:
        with open(tmp, "wb") as fh:
            fh.write(FORMAT + marshal.dumps(code))
        os.replace(tmp, d / f"{key}.bin")
    except OSError:
        try:
            tmp.unlink()
        except OSError:
            pass

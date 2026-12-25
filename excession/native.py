# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""native-1 (D-055): compile Excession to a native executable and run it.

`exc FILE.exc` = compile (cached) + run the native program. The bootstrap (Python-hosted) path runs only a program
the native back end does not cover yet (reason shown by --verbose), or when no C compiler exists (always told on
stderr, never silent). If a native program stops on a runtime error, the program is replayed on the bootstrap path
so the output and the diagnostic are exactly the ones the language defines (see cgen.py).
"""
from __future__ import annotations

import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

# Optimize levels (`-O` / `--optimize`). Every level gives identical results (tests run all three).
LEVELS = ("debug", "default", "max")
_COMMON = ["-std=c11", "-ffp-contract=off", "-w"]
_LEVEL_FLAGS = {
    "debug": ["-O0", "-g"],
    "default": ["-O2"],
    # max: every lever native-1 has. -fno-math-errno is safe: generated code never reads errno (domain checks
    # are explicit). -march=native ties the binary to this CPU (the cache key includes the CPU).
    "max": ["-O3", "-march=native", "-fno-math-errno", "-funroll-loops"],
}
# Floating-point contraction stays off at every level: FMA would change results (D-055, byte-identical output).
FORBIDDEN_FLAGS = ("-ffast-math", "-Ofast", "-ffp-contract=fast", "-funsafe-math-optimizations")
# native-2 (D-058, owner order 2026-12-14 23:50): familiar gcc spellings. Each maps to exactly the gcc flag.
# -Ofast is the only opt-in that may change results (last float digits; it implies -ffast-math): documented.
GCC_LEVELS = {"O0": ["-O0"], "O1": ["-O1"], "O2": ["-O2"], "O3": ["-O3"], "Os": ["-Os"], "Ofast": ["-Ofast"]}
UNSAFE_LEVELS = ("Ofast",)


def find_cc(env: dict | None = None) -> str | None:
    """System C compiler: $EXC_CC, $CC, then cc, gcc, clang (gcc/clang syntax; MSVC `cl` is native-2)."""
    env = os.environ if env is None else env
    for var in ("EXC_CC", "CC"):
        v = (env.get(var) or "").strip()
        if v:
            p = shutil.which(v)
            if p:
                return p
    for name in ("cc", "gcc", "clang"):
        p = shutil.which(name)
        if p:
            return p
    return None


def cc_flags(level: str, extra: tuple[str, ...] | list[str] = ()) -> list[str]:
    """C compiler flags for an optimize level (LEVELS or a gcc spelling in GCC_LEVELS) plus pass-through flags
    (-march=, -mtune=, -g, -Wall, -Werror). -Wall/-Werror replace the default -w."""
    if level in LEVELS:
        flags = _COMMON + _LEVEL_FLAGS[level]
    elif level in GCC_LEVELS:
        flags = _COMMON + GCC_LEVELS[level]
    else:
        raise ValueError(f"unknown optimize level {level!r}")
    extra = list(extra)
    if any(f in ("-Wall", "-Werror") for f in extra):
        flags = [f for f in flags if f != "-w"]
    if any(f.startswith("-march=") for f in extra):
        flags = [f for f in flags if not f.startswith("-march=")]
    flags = flags + [f for f in extra if f not in flags]
    assert level in UNSAFE_LEVELS or not any(f in FORBIDDEN_FLAGS for f in flags)
    return flags


def _cpu_id() -> str:
    """Identity of this CPU for -march=native binaries (model + feature flags)."""
    try:
        txt = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace")
        keep = [ln for ln in txt.splitlines() if ln.startswith(("model name", "flags", "Features", "CPU part"))]
        return hashlib.sha256("\n".join(sorted(set(keep))).encode()).hexdigest()[:16]
    except OSError:
        return platform.machine() + "|" + platform.processor()


def _cc_id(cc: str) -> str:
    real = os.path.realpath(cc)
    try:
        st = os.stat(real)
        return f"{real}|{st.st_size}|{int(st.st_mtime)}"
    except OSError:
        return real


def native_key(source: str, file: str, cc: str, level: str, regions: bool = True,
               extra: tuple[str, ...] | list[str] = ()) -> str:
    from excession import __version__
    from excession.compcache import compiler_fingerprint

    h = hashlib.sha256(b"excession-native-1\0")
    flags = cc_flags(level, extra)
    parts = [__version__, compiler_fingerprint(), _cc_id(cc), " ".join(flags), level, str(regions), file,
             platform.system(), platform.machine()]
    if "-march=native" in flags:
        parts.append(_cpu_id())
    for p in parts:
        h.update(p.encode("utf-8") + b"\0")
    h.update(source.encode("utf-8"))
    return h.hexdigest()


@dataclass
class Native:
    exe: str | None            # path of the native program, or None when the bootstrap path must run
    reason: str = ""           # why not native (for --verbose / the stderr note)
    cached: bool = False
    c_source: str | None = None


def generate(source: str, file: str, *, regions: bool = True):
    """(c_source, None) or (None, reason). Diagnostics from the checker are reported by the bootstrap path."""
    from excession.cgen import NotNative, generate_c
    from excession.compiler import check_source

    checked, diags = check_source(source, file)
    if diags or checked is None:
        return None, "the program has errors"
    try:
        return generate_c(checked, file, use_regions=regions), None
    except NotNative as exc:
        return None, f"not in the native subset yet: {exc}"


def exe_suffix() -> str:
    return ".exe" if os.name == "nt" else ""


def compile_c(c_source: str, out: str, cc: str, level: str,
              extra: tuple[str, ...] | list[str] = ()) -> tuple[bool, str]:
    """Write `out` atomically (private temp dir + os.replace); returns (ok, compiler messages)."""
    out_p = Path(out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="exc-native-") as td:
        cfile = Path(td) / "prog.c"
        cfile.write_text(c_source, encoding="utf-8")
        tmp_exe = Path(td) / ("prog" + exe_suffix())
        cmd = [cc, *cc_flags(level, extra), str(cfile), "-o", str(tmp_exe), "-lm"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0 and "-march=native" in cmd:  # some compilers (older Apple clang) lack it
            cmd = [c for c in cmd if c != "-march=native"]
            proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0 or not tmp_exe.exists():
            return False, proc.stderr[-4000:]
        tmp_final = out_p.with_name(out_p.name + f".tmp{os.getpid()}")
        shutil.copy2(tmp_exe, tmp_final)
        os.replace(tmp_final, out_p)
    return True, ""


def _bin_dir() -> Path | None:
    from excession import compcache

    d = compcache.cache_dir()
    if d is None:
        return None
    b = d.parent / "native"
    try:
        b.mkdir(mode=0o700, parents=True, exist_ok=True)
    except OSError:
        return None
    return b


def prepare(source: str, file: str, level: str = "default", *, regions: bool = True,
            extra: tuple[str, ...] | list[str] = ()) -> Native:
    """Native executable for this program (from the cache when unchanged)."""
    cc = find_cc()
    if cc is None:
        return Native(None, "no C compiler found (install one: see INSTALL.md, 'C compiler')")
    key = native_key(source, file, cc, level, regions, extra)
    bdir = _bin_dir()
    if bdir is not None:
        exe = bdir / (key[:40] + exe_suffix())
        if exe.exists():
            return Native(str(exe), cached=True)
    else:
        exe = Path(tempfile.mkdtemp(prefix="exc-run-")) / ("prog" + exe_suffix())
    csrc, why = generate(source, file, regions=regions)
    if csrc is None:
        return Native(None, why or "")
    ok, msg = compile_c(csrc, str(exe), cc, level, extra)
    if not ok:
        return Native(None, "internal: the C compiler rejected generated code (please report): " + msg.strip()[:300])
    return Native(str(exe), c_source=csrc)


def run_native(exe: str, source: str, file: str, *, capture: bool = False):
    """Run the native program; on a non-zero exit replay on the bootstrap path for the exact output/diagnostic.

    Returns (RunResult-like ok flag, stdout text if captured, diagnostics result or None)."""
    from excession.compiler import RunResult, run_source

    def emit(data: bytes) -> None:
        if capture or not data:
            return
        buf = getattr(sys.stdout, "buffer", None)
        if buf is not None:
            sys.stdout.flush()
            buf.write(data)
            buf.flush()
        else:  # stdout replaced by a text stream (tests, embedding)
            sys.stdout.write(data.decode("utf-8", errors="replace"))

    sent = bytearray()
    with subprocess.Popen([exe], stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        assert proc.stdout is not None
        while True:
            chunk = proc.stdout.read1(65536) if hasattr(proc.stdout, "read1") else proc.stdout.read(65536)
            if not chunk:
                break
            sent += chunk
            emit(chunk)
        if proc.stderr is not None:
            proc.stderr.read()
        rc = proc.wait()
    text = sent.decode("utf-8", errors="replace")
    if rc == 0:
        return RunResult(ok=True, stdout=text if capture else "", sources={file: source})
    # Replay: the bootstrap path defines the exact message; print only what the native run has not printed yet.
    res = run_source(source, file, capture_stdout=True, cache=True)
    py_out = res.stdout.encode("utf-8")
    rest = py_out[len(sent):] if py_out.startswith(bytes(sent)) else b""
    emit(rest)
    full = (bytes(sent) + rest).decode("utf-8", errors="replace")
    return RunResult(ok=res.ok, stdout=full if capture else "", diagnostics=res.diagnostics, sources={file: source})


def build(path: str, out: str | None, level: str, extra: tuple[str, ...] | list[str] = ()) -> tuple[int, str]:
    """`exc build FILE.exc [-o OUT]`: (exit code, message)."""
    from excession.compiler import read_source_file

    loaded = read_source_file(path)
    if not isinstance(loaded, tuple):
        return 1, loaded.render_text({})
    file, src = loaded
    cc = find_cc()
    if cc is None:
        return 1, ("error: no C compiler found. Excession compiles to native code with the system C compiler.\n"
                   "  Linux: sudo apt install gcc (or dnf install gcc)   macOS: xcode-select --install\n"
                   "  Windows: winget install LLVM.LLVM   (details: INSTALL.md, 'C compiler')")
    csrc, why = generate(src, file)
    if csrc is None:
        if why == "the program has errors":
            from excession.compiler import check_file

            return 1, check_file(path).render_errors()
        return 1, f"error: cannot build a native program yet: {why}"
    target = out or (str(Path(path).with_suffix("")) + exe_suffix())
    ok, msg = compile_c(csrc, target, cc, level, extra)
    if not ok:
        return 1, "internal error: the C compiler rejected generated code (please report):\n" + msg
    return 0, f"built {target} (optimize={level}{''.join(' ' + f for f in extra)})"

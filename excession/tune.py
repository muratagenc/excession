# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""`exc tune` (D-049): check this computer's hardware/software and offer excession speed settings.

Murat's rules, enforced here:
- Never edits, moves or deletes an existing file. The only write is a NEW `tune-NNNN.json`
  (opened with mode "x"), and `--undo` deletes only the newest one, only if its checksum still
  matches (a file the user edited is left alone).
- Every change is listed (what, why, effect, undo) and applied only after "yes". Default is no.
  `--json` never writes, whatever else is set (D-053). No TTY, CI, `--no` or EXCESSION_TUNE=no:
  never prompts, never writes (unless --yes or EXCESSION_TUNE=yes).
- A tune file records the hardware fingerprint; it stops applying on other hardware (D-053).
- Things outside excession (Python, drivers, compilers, disk) are print-only advice.
- No speed numbers: none are measured yet (SCORECARD.md §6), so messages say "may help".
"""
from __future__ import annotations

import datetime as _dt
import json
import math
import os
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping

from excession import __version__
from excession.hwprofile import NOT_DETECTED, ProbeEnv, _resolve_tool, detect_hardware
from excession.settings import (
    CREATED_BY,
    NO_WORDS,
    SETTINGS_SCHEMA,
    cache_root,
    checksum,
    config_dir,
    hint_marker,
    is_ci,
    load_settings,
    tune_files,
    user_keys,
)

GIB = 1024 ** 3
LOW_DISK_BYTES = 1 * GIB   # below this at a excession folder: print a warning
LOW_FREE_RAM_BYTES = 1 * GIB
LOW_TOTAL_RAM_BYTES = 4 * GIB
YES_WORDS = ("yes", "y", "1", "true", "on")


def _default_affinity() -> int | None:
    try:
        return len(os.sched_getaffinity(0))  # type: ignore[attr-defined]
    except (AttributeError, OSError):
        return None


def _default_free_ram_windows() -> int | None:
    if sys.platform != "win32":
        return None
    try:
        import ctypes

        class _Mem(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
                (n, ctypes.c_ulonglong)
                for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")
            ]

        st = _Mem()
        st.dwLength = ctypes.sizeof(_Mem)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):  # type: ignore[attr-defined]
            return int(st.ap)
    except Exception:
        return None
    return None


def _default_disk_free(path: str) -> int | None:
    p = Path(path)
    for cand in (p, *p.parents):  # nearest existing ancestor (the folder may not exist yet)
        try:
            if cand.exists():
                return shutil.disk_usage(str(cand)).free
        except OSError:
            return None
    return None


@dataclass
class TuneEnv:
    """Injectable world for `exc tune` so every branch is unit-testable."""

    probe: ProbeEnv = field(default_factory=ProbeEnv)
    affinity: Callable[[], int | None] = _default_affinity
    free_ram_windows: Callable[[], int | None] = _default_free_ram_windows
    disk_free: Callable[[str], int | None] = _default_disk_free
    stdin_isatty: Callable[[], bool] = lambda: bool(getattr(sys.stdin, "isatty", lambda: False)())
    input_fn: Callable[[str], str] = input
    out: Callable[[str], None] = lambda s: print(s)
    python_impl: str = field(default_factory=lambda: sys.implementation.name)
    python_info: tuple[int, int] = field(default_factory=lambda: (sys.version_info[0], sys.version_info[1]))
    data_dir: str = field(default_factory=lambda: str(Path(__file__).resolve().parent.parent))


# ---------------------------------------------------------------- facts


def _usable_cpus(tenv: TuneEnv, logical: int | None) -> int | None:
    """CPUs this process may really use: min(logical, affinity, cgroup v2 quota)."""
    counts = [c for c in (logical, tenv.affinity()) if isinstance(c, int) and c > 0]
    raw = tenv.probe.read_text("/sys/fs/cgroup/cpu.max") if tenv.probe.system == "linux" else None
    if raw:
        parts = raw.split()
        if len(parts) == 2 and parts[0] != "max":
            try:
                counts.append(max(1, math.ceil(int(parts[0]) / int(parts[1]))))
            except (ValueError, ZeroDivisionError):
                pass
    return min(counts) if counts else None


def _free_ram(tenv: TuneEnv) -> int | None:
    system = tenv.probe.system
    if system == "linux":
        for line in (tenv.probe.read_text("/proc/meminfo") or "").splitlines():
            if line.startswith("MemAvailable:"):  # includes reclaimable cache; MemFree does not
                try:
                    return int(line.split()[1]) * 1024
                except (IndexError, ValueError):
                    return None
        return None
    if system == "windows":
        return tenv.free_ram_windows()
    return None


def _cache_dir(vars_map: Mapping[str, str], system: str) -> str:
    return str(cache_root(vars_map, system))


def gather_facts(tenv: TuneEnv) -> dict[str, Any]:
    probe = tenv.probe
    profile = detect_hardware(probe)
    vars_map = probe.env_vars
    cfg = config_dir(vars_map, probe.system)
    folders = {"config": str(cfg), "install": tenv.data_dir, "cache": _cache_dir(vars_map, probe.system)}
    compilers = ("cl", "clang", "gcc") if probe.system == "windows" else ("cc", "clang", "gcc")
    c_compiler = next((c for c in compilers if _resolve_tool(probe, c)), None)
    return {
        "profile": profile,
        "usable_cpus": _usable_cpus(tenv, profile["cpu"].get("logical_threads")),
        "free_ram_bytes": _free_ram(tenv),
        "disk_free_bytes": {k: tenv.disk_free(v) for k, v in folders.items()},
        "folders": folders,
        "python": {"implementation": tenv.python_impl, "version": list(tenv.python_info)},
        "c_compiler": c_compiler,
        "nvidia_smi": bool(_resolve_tool(probe, "nvidia-smi")),
        "rocm_smi": bool(_resolve_tool(probe, "rocm-smi", ("/opt/rocm/bin/rocm-smi",))),
        "config_dir": str(cfg),
    }


# ---------------------------------------------------------------- suggestions


def _item(sid: str, kind: str, what: str, why: str, effect: str, undo: str, **extra: Any) -> dict[str, Any]:
    return {"id": sid, "kind": kind, "what": what, "why": why, "effect": effect, "undo": undo, **extra}


def build_suggestions(facts: dict[str, Any], current: dict[str, Any], user_set: set[str]) -> list[dict[str, Any]]:
    """`apply` items change only excession's own settings; `advice` items are print-only."""
    out: list[dict[str, Any]] = []
    prof = facts["profile"]
    system = prof["os"]["system"]
    advice_undo = "nothing to undo: excession changes nothing for this"

    usable = facts.get("usable_cpus")
    logical = prof["cpu"].get("logical_threads")
    if isinstance(usable, int) and usable >= 1:
        if "workers" in user_set:
            out.append(_item("workers", "advice", f"Keep your own `workers` value in settings.json",
                             "you set it by hand; tune never overrides your settings", "none", advice_undo))
        elif current.get("workers") != usable:
            why = f"{usable} CPU(s) are usable by excession"
            if isinstance(logical, int) and logical > usable:
                why += f" (the machine has {logical}, but CPU affinity or a container quota limits this process)"
            out.append(_item(
                "workers", "apply", f"Set `par` worker count to {usable}", why,
                "no effect in 0.1; used by `par` from 0.1.1, where matching workers to usable CPUs may help "
                "avoid oversubscription (not measured yet)",
                "exc tune --undo", setting={"workers": usable}))

    free_ram = facts.get("free_ram_bytes")
    total_ram = prof["ram"].get("total_bytes")
    if (isinstance(free_ram, int) and free_ram < LOW_FREE_RAM_BYTES) or (
        isinstance(total_ram, int) and total_ram < LOW_TOTAL_RAM_BYTES
    ):
        out.append(_item("ram-low", "advice", "Close other programs before running large excession programs",
                         f"free RAM {_gib(free_ram)} of {_gib(total_ram)} total",
                         "may help: less swapping to disk", advice_undo))

    for label, free in facts["disk_free_bytes"].items():
        if isinstance(free, int) and free < LOW_DISK_BYTES:
            folder = facts["folders"][label]
            hint = ("set EXCESSION_CACHE_DIR (or `cache_dir` in settings.json) to a folder on a disk with space"
                    if label == "cache" else "free some disk space on that drive")
            out.append(_item(f"disk-low-{label}", "advice", f"Low disk space at the {label} folder: {hint}",
                             f"{_gib(free)} free at {folder}", "avoids failures when excession writes files",
                             advice_undo))

    py = facts["python"]
    if py["implementation"] != "cpython":
        out.append(_item("python-impl", "advice", "Use CPython (python.org) to run excession",
                         f"this is {py['implementation']}; excession is tested on CPython only",
                         "may avoid untested behaviour", advice_undo))
    elif tuple(py["version"]) < (3, 11):
        out.append(_item("python-upgrade", "advice",
                         "Install Python 3.11 or newer, then re-run the installer: https://www.python.org/downloads/",
                         f"this is Python {py['version'][0]}.{py['version'][1]}; CPython 3.11 added a faster "
                         "interpreter (https://docs.python.org/3/whatsnew/3.11.html)",
                         "may help: excession 0.1 runs on the Python interpreter", advice_undo))

    if not facts.get("c_compiler"):
        cmd = {"linux": "sudo apt install build-essential   (Fedora: sudo dnf install gcc)",
               "darwin": "xcode-select --install",
               "windows": "https://visualstudio.microsoft.com/visual-cpp-build-tools/"}.get(system, "install a C compiler")
        out.append(_item("c-compiler", "advice", f"Install a C compiler when you want 0.3 native code: {cmd}",
                         "no C compiler found (cc/clang/gcc/cl)",
                         "no effect in 0.1; the C backend arrives in 0.3 and may help then", advice_undo))

    gpus = prof.get("gpus") or []
    vendors = {g.get("vendor") for g in gpus}
    if "NVIDIA" in vendors and not facts.get("nvidia_smi"):
        out.append(_item("gpu-nvidia-driver", "advice",
                         "Install the NVIDIA driver (it brings nvidia-smi): https://www.nvidia.com/Download/index.aspx",
                         "an NVIDIA GPU was found but nvidia-smi was not",
                         "no effect before 0.5; GPU offload arrives in 0.5", advice_undo))
    if "AMD" in vendors and system == "linux" and not facts.get("rocm_smi"):
        out.append(_item("gpu-amd-rocm", "advice",
                         "Install ROCm if your AMD GPU is supported: https://rocm.docs.amd.com/",
                         "an AMD GPU was found but rocm-smi was not",
                         "no effect before 0.5; GPU offload arrives in 0.5", advice_undo))
    if gpus:
        names = ", ".join(str(g.get("name", NOT_DETECTED)) for g in gpus)
        out.append(_item("gpu-later", "advice", "Nothing to change for your GPU yet",
                         f"found: {names}", "excession uses GPUs from 0.5 (setting `gpu`, default auto)",
                         advice_undo))
    return out


def _gib(n: Any) -> str:
    return f"{n / GIB:.1f} GiB" if isinstance(n, int) else NOT_DETECTED


# ---------------------------------------------------------------- writing and undo


def write_tune_file(folder: Path, settings: dict[str, Any], fingerprint: str | None = None) -> Path:
    """Create the next `tune-NNNN.json`. Mode "x": never replaces an existing file. If writing fails,
    the half-written file is removed and the OSError says so (D-053)."""
    folder.mkdir(parents=True, exist_ok=True)
    existing = tune_files(folder)
    num = (existing[0][0] if existing else 0) + 1
    body: dict[str, Any] = {
        "schema_version": SETTINGS_SCHEMA,
        "created_by": CREATED_BY,
        "created_at": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "excession_version": __version__,
        "hardware_fingerprint": fingerprint,
        "settings": settings,
    }
    body["checksum"] = checksum(body)
    payload = json.dumps(body, indent=2, sort_keys=True) + "\n"
    for n in range(num, num + 100):
        path = folder / f"tune-{n:04d}.json"
        try:
            fh = open(path, "x", encoding="utf-8", newline="\n")
        except FileExistsError:
            continue
        try:
            with fh:
                fh.write(payload)
            return path
        except OSError as exc:  # the `with` has closed the file, so Windows lets us remove it
            try:
                path.unlink()
                fate = f"removed the half-written {path.name}"
            except FileNotFoundError:
                fate = f"{path.name} was not left behind"
            except OSError as exc2:
                fate = f"could NOT remove the half-written {path} ({exc2}); delete it yourself"
            raise OSError(f"could not save {path.name} ({exc}); {fate}") from exc
    raise OSError("could not create a new tune settings file")


def undo(folder: Path) -> tuple[bool, str]:
    files = tune_files(folder)
    if not files:
        return True, f"Nothing to undo: no tune settings file in {folder}."
    path = files[0][1]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = None
    if not isinstance(data, dict) or data.get("created_by") != CREATED_BY or data.get("checksum") != checksum(data):
        return False, f"Left {path} alone: it was changed after tune wrote it. Delete it yourself if you want."
    path.unlink()
    return True, f"Removed {path}; excession now uses the settings it had before that tune run."


# ---------------------------------------------------------------- CLI


def _mode(args: Any, vars_map: Mapping[str, str], tenv: TuneEnv) -> str:
    """'yes' | 'no' | 'ask'. Order: --json > --no > EXCESSION_TUNE=no > --yes > EXCESSION_TUNE=yes > CI > TTY > no."""
    env_val = (vars_map.get("EXCESSION_TUNE") or "").strip().lower()
    if getattr(args, "json", False) or getattr(args, "no", False) or env_val in NO_WORDS:
        return "no"
    if getattr(args, "yes", False) or env_val in YES_WORDS:
        return "yes"
    if is_ci(vars_map):
        return "no"
    try:
        return "ask" if tenv.stdin_isatty() else "no"
    except Exception:
        return "no"


def _ask(tenv: TuneEnv, prompt: str) -> str:
    try:
        ans = tenv.input_fn(prompt)
    except (EOFError, KeyboardInterrupt, OSError):
        return "quit"
    ans = (ans or "").strip().lower()
    return {"y": "yes", "yes": "yes", "a": "all", "all": "all", "q": "quit", "none": "quit"}.get(ans, "no")


def run_tune(args: Any, tenv: TuneEnv | None = None) -> int:
    tenv = tenv or TuneEnv()
    vars_map = tenv.probe.env_vars
    folder = config_dir(vars_map, tenv.probe.system)

    as_json = getattr(args, "json", False)
    if getattr(args, "undo", False):
        if as_json:  # --json never writes, and removing a file is a write (D-053)
            tenv.out(json.dumps({"error": "--undo cannot be combined with --json (--json never changes files)",
                                 "written": None}))
            return 1
        ok, msg = undo(folder)
        tenv.out(msg)
        return 0 if ok else 1

    if getattr(args, "show", False):
        current, source, warnings = load_settings(vars_map, folder)
        if as_json:
            tenv.out(json.dumps({"settings": current, "source": source, "warnings": warnings},
                                indent=2, sort_keys=True))
            return 0
        for key, val in current.items():
            tenv.out(f"{key} = {json.dumps(val)}   (from {source[key]})")
        for w in warnings:
            tenv.out(f"warning: {w}")
        return 0

    facts = gather_facts(tenv)
    fingerprint = facts["profile"].get("fingerprint")
    current, source, warnings = load_settings(vars_map, folder, fingerprint=fingerprint)
    items = build_suggestions(facts, current, user_keys(folder, vars_map))
    mode = _mode(args, vars_map, tenv)
    chosen: dict[str, Any] = {}
    applyable = [i for i in items if i["kind"] == "apply"]

    if as_json:
        tenv.out(json.dumps({"facts": facts, "suggestions": items, "mode": mode, "written": None,
                             "warnings": warnings}, indent=2, sort_keys=True, default=str))
        return 0

    tenv.out(_render_facts(facts))
    for w in warnings:
        tenv.out(f"warning: {w}")
    if not items:
        tenv.out("No suggestions: excession has nothing to change on this computer.")
        return 0
    tenv.out("\nSuggestions (excession changes only its own settings, and only if you say yes):")
    for n, i in enumerate(items, 1):
        tag = "excession setting" if i["kind"] == "apply" else "advice only, you run it"
        tenv.out(f"\n {n}. [{tag}] {i['what']}\n    why:    {i['why']}\n    effect: {i['effect']}\n    undo:   {i['undo']}")

    if not applyable:
        return 0
    if mode == "no":
        tenv.out("\nNothing changed. Run `exc tune` in a terminal to choose, or `exc tune --yes`.")
        return 0
    if mode == "yes":
        for i in applyable:
            chosen.update(i["setting"])
    else:
        tenv.out("")
        yes_all = False
        for i in applyable:
            ans = "yes" if yes_all else _ask(tenv, f"Apply \"{i['what']}\"? [y]es / [N]o / [a]ll / [q] none: ")
            if ans == "quit":
                break
            if ans == "all":
                yes_all = True
                ans = "yes"
            if ans == "yes":
                chosen.update(i["setting"])
    if not chosen:
        tenv.out("Nothing changed.")
        return 0
    try:
        path = write_tune_file(folder, chosen, fingerprint)
    except OSError as exc:
        tenv.out(f"error: {exc}. No setting was changed.")
        return 1
    tenv.out(f"Saved {', '.join(f'{k}={v}' for k, v in chosen.items())} to {path} (new file; undo: exc tune --undo).")
    return 0


def _render_facts(facts: dict[str, Any]) -> str:
    prof = facts["profile"]
    cpu = prof["cpu"]
    gpus = ", ".join(str(g.get("name")) for g in prof.get("gpus") or []) or "none found"
    npus = ", ".join(str(n.get("name")) for n in prof.get("npus") or []) or "none found"
    disk = ", ".join(f"{k} {_gib(v)}" for k, v in facts["disk_free_bytes"].items())
    py = facts["python"]
    return "\n".join([
        "exc tune: checking this computer (read-only)",
        f"  OS:      {prof['os']['system']} {prof['os']['release']} ({cpu.get('arch')})",
        f"  CPU:     {cpu.get('model')}; {cpu.get('logical_threads')} threads, {facts.get('usable_cpus')} usable;"
        f" SIMD {', '.join(cpu.get('simd') or []) or 'none found'}",
        f"  RAM:     {_gib(prof['ram'].get('total_bytes'))} total, {_gib(facts.get('free_ram_bytes'))} free",
        f"  GPU:     {gpus}",
        f"  NPU/TPU: {npus}",
        f"  Disk:    free at {disk}",
        f"  Python:  {py['implementation']} {py['version'][0]}.{py['version'][1]}",
        f"  C compiler: {facts.get('c_compiler') or 'none found'}",
    ])


def main_tune(args: Any) -> int:
    try:
        return run_tune(args)
    except Exception as exc:  # never a traceback; installers wrap tune with `|| say warning`
        if getattr(args, "json", False):
            print(json.dumps({"error": f"exc tune did not complete: {exc}", "written": None}))
            return 1
        print(f"warning: exc tune did not complete ({exc}); nothing changed.", file=sys.stderr)
        return 0


def first_run_hint(vars_map: Mapping[str, str] | None = None) -> None:
    """Once per user, on an interactive `exc run`: one stderr line pointing at `exc tune`.
    For pip/deb/snap installs, which have no user-level installer hook. No probing, no stdout.
    The marker goes in the cache folder; the config folder is only read, never created (D-053)."""
    vars_map = os.environ if vars_map is None else vars_map
    try:
        if is_ci(vars_map) or (vars_map.get("EXCESSION_TUNE") or "").strip().lower() in NO_WORDS:
            return
        if not (sys.stderr.isatty() and sys.stdin.isatty()):
            return
        marker = hint_marker(vars_map)
        if marker.exists():
            return
        tuned = bool(tune_files(config_dir(vars_map)))
        marker.parent.mkdir(parents=True, exist_ok=True)
        with open(marker, "x", encoding="utf-8") as fh:  # written even when already tuned, so later
            fh.write("excession showed the `exc tune` tip once (D-049).\n")  # runs skip the import (D-053)
        if tuned:
            return  # already tuned: no tip, just the marker
        print("tip: run `exc tune` to check this computer for excession speed settings "
              "(it asks before changing anything).", file=sys.stderr)
    except Exception:
        return

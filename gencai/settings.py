# Copyright 2026 Murat A. Genc. Apache-2.0.
"""gencai's own settings (D-049): read-only loader used by the runtime and by `gencai tune`.

Files live in the gencai config folder (same folder as hw.json):
  settings.json      written by the USER by hand; gencai never creates or changes it.
  tune-NNNN.json     written ONLY by `gencai tune`, each one created new (never edited). All valid
                     tune files merge, the newest (highest NNNN) wins per key (D-053). Each records
                     the `hardware_fingerprint` it was made for; a file made for other hardware
                     does not apply. `gencai tune --undo` removes the newest one.
Precedence (highest first): GENCAI_* environment variables > settings.json > tune files
> built-in defaults. Only settings.json and GENCAI_* are user caps. A bad value is ignored with one warning and the default is used; a bad
setting never stops a program.

Keys (schema_version 1):
  workers    int 1..1024 or null  worker count for `par` (used from 0.1.1; no effect in 0.1)
  gpu        "auto" | "off"       GPU offload switch (used from 0.5; no effect before)
  cache_dir  absolute path or null  where the compile cache goes (used from 0.1.1, D-051)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Mapping

SETTINGS_SCHEMA = 1
USER_FILE = "settings.json"
TUNE_RE = re.compile(r"^tune-(\d{4})\.json$")
CREATED_BY = "gencai tune"
DEFAULTS: dict[str, Any] = {"workers": None, "gpu": "auto", "cache_dir": None}
ENV_KEYS = {"workers": "GENCAI_WORKERS", "gpu": "GENCAI_GPU", "cache_dir": "GENCAI_CACHE_DIR"}
MAX_WORKERS = 1024
HINT_FILE = ".tune-hint-shown"
NOT_CI = ("", "0", "false", "no")
NO_WORDS = ("no", "n", "0", "false", "off")  # GENCAI_TUNE values that mean "never"


def _is_windows(system: str | None) -> bool:
    # sys.platform instead of importing `platform` (+0.5 ms): this module is on the `gencai run` path (D-053).
    return system.lower() == "windows" if system else sys.platform == "win32"


def is_ci(env_vars: Mapping[str, str]) -> bool:
    """CI counts only if its value is not in {"", "0", "false", "no"} (trimmed, any case) (D-053)."""
    return (env_vars.get("CI") or "").strip().lower() not in NOT_CI


def cache_root(env_vars: Mapping[str, str] | None = None, system: str | None = None) -> Path:
    """gencai's user cache folder: GENCAI_CACHE_DIR, else LOCALAPPDATA/XDG_CACHE_HOME (no probing)."""
    vars_map = os.environ if env_vars is None else env_vars
    if vars_map.get("GENCAI_CACHE_DIR"):
        return Path(vars_map["GENCAI_CACHE_DIR"])
    if _is_windows(system):
        base = vars_map.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(base) / "gencai" / "cache"
    return Path(vars_map.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")) / "gencai"


def hint_marker(env_vars: Mapping[str, str] | None = None, system: str | None = None) -> Path:
    """The once-only `gencai tune` tip marker lives in the cache folder, never the config folder (D-053)."""
    return cache_root(env_vars, system) / HINT_FILE


def config_dir(env_vars: Mapping[str, str] | None = None, system: str | None = None) -> Path:
    """The gencai config folder. Unlike `default_hw_path`, never the pre-rename legacy folder."""
    vars_map = os.environ if env_vars is None else env_vars
    override = vars_map.get("GENCAI_CONFIG_DIR") or vars_map.get("EXCESSION_CONFIG_DIR")  # rename-compat
    if override:
        return Path(override)
    if _is_windows(system):
        appdata = vars_map.get("APPDATA") or vars_map.get("LOCALAPPDATA")
        base = Path(appdata) if appdata else Path.home() / ".config"
    else:
        xdg = vars_map.get("XDG_CONFIG_HOME")
        base = Path(xdg) if xdg else Path.home() / ".config"
    return base / "gencai"


def validate(key: str, value: Any) -> tuple[bool, Any]:
    """Return (ok, normalised value). Rejects bools posing as ints and out-of-range values."""
    if value is None:
        return True, None
    if key == "workers":
        if isinstance(value, str) and value.strip().isdigit():
            value = int(value.strip())
        if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= MAX_WORKERS:
            return True, value
        return False, None
    if key == "gpu":
        if isinstance(value, str) and value.strip().lower() in ("auto", "off"):
            return True, value.strip().lower()
        return False, None
    if key == "cache_dir":
        if isinstance(value, str) and value.strip() and os.path.isabs(value.strip()):
            return True, value.strip()
        return False, None
    return False, None


def checksum(body: dict[str, Any]) -> str:
    """SHA-256 of a tune file's content without its own `checksum` key (canonical JSON)."""
    import hashlib  # lazy: ~1.9 ms, needed only by `gencai tune`, not by `gencai run` (D-053)

    clean = {k: v for k, v in body.items() if k != "checksum"}
    return hashlib.sha256(json.dumps(clean, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def tune_files(folder: Path) -> list[tuple[int, Path]]:
    """Tune-created settings files, newest (highest number) first."""
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    found = [(int(m.group(1)), folder / n) for n in names if (m := TUNE_RE.match(n))]
    return sorted(found, reverse=True)


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ValueError


def _apply_layer(
    merged: dict[str, Any], source: dict[str, str], values: Mapping[str, Any], label: str, warnings: list[str]
) -> None:
    for key in DEFAULTS:
        if key not in values:
            continue
        ok, norm = validate(key, values[key])
        if ok:
            merged[key] = norm
            source[key] = label
        else:
            warnings.append(f"ignored {key}={values[key]!r} from {label} (bad value)")


def hw_json_fingerprint(folder: Path) -> str | None:
    """The fingerprint saved in hw.json, or None. Pure JSON read: no probing on the run path."""
    data = _read_json(folder / "hw.json")
    fp = data.get("fingerprint") if isinstance(data, dict) else None
    return fp if isinstance(fp, str) and fp else None


def load_settings(
    env_vars: Mapping[str, str] | None = None, folder: Path | None = None, fingerprint: str | None = None
) -> tuple[dict[str, Any], dict[str, str], list[str]]:
    """Return (settings, source-of-each-key, warnings). Never raises, never writes.

    `fingerprint` is this machine's hardware fingerprint (`gencai tune` passes the live one); when
    None it is read from hw.json. If it is still unknown, tune files apply ("unknown" is never
    "changed", gov-1 ruling C)."""
    vars_map = os.environ if env_vars is None else env_vars
    folder = folder or config_dir(vars_map)
    merged = dict(DEFAULTS)
    source = {k: "default" for k in DEFAULTS}
    warnings: list[str] = []
    files = tune_files(folder)
    current = fingerprint if fingerprint is not None else (hw_json_fingerprint(folder) if files else None)

    for _num, path in reversed(files):  # oldest first, so the newest file wins each key it sets
        data = _read_json(path)
        if not (
            isinstance(data, dict)
            and data.get("schema_version") == SETTINGS_SCHEMA
            and isinstance(data.get("settings"), dict)
        ):
            warnings.append(f"ignored {path.name} (unreadable or unknown schema_version)")
            continue
        made_for = data.get("hardware_fingerprint")
        if not isinstance(made_for, str) or not made_for:
            warnings.append(f"ignored {path.name} (written before hardware fingerprints; run `gencai tune` again)")
            continue
        if current and made_for != current:
            warnings.append(f"ignored {path.name} (made for different hardware; run `gencai tune` again)")
            continue
        _apply_layer(merged, source, data["settings"], path.name, warnings)

    user = folder / USER_FILE
    if user.exists():
        data = _read_json(user)
        if isinstance(data, dict) and data.get("schema_version", SETTINGS_SCHEMA) == SETTINGS_SCHEMA:
            _apply_layer(merged, source, data, USER_FILE, warnings)
        else:
            warnings.append(f"ignored {USER_FILE} (unreadable or unknown schema_version)")

    env_layer = {k: vars_map[e] for k, e in ENV_KEYS.items() if vars_map.get(e)}
    _apply_layer(merged, source, env_layer, "environment", warnings)
    return merged, source, warnings


def user_keys(folder: Path, env_vars: Mapping[str, str] | None = None) -> set[str]:
    """User caps: keys set in settings.json or by a GENCAI_* variable (tune never offers to change those)."""
    vars_map = os.environ if env_vars is None else env_vars
    data = _read_json(folder / USER_FILE)
    keys = {k for k in DEFAULTS if isinstance(data, dict) and k in data}
    return keys | {k for k, e in ENV_KEYS.items() if vars_map.get(e)}

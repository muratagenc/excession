"""excession: Excession: a new programming language - as easy as Python, as fast as C/Rust, safe by default, AI-native (debate-team built)

    python3 -m excession run
Shared code comes from ~/sharedlib (`proj lib`). This project never reads another project's files.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sharedlib.logs import Logger
from sharedlib.locks import RunLock
from sharedlib import files
from sharedlib import llmjson

ROOT = Path(__file__).resolve().parents[1]
log = Logger(ROOT / "logs" / "excession.log")


def run() -> int:
    lock = RunLock(ROOT / "state" / "run.lock")
    if not lock.acquire(wait_s=60):
        log("another run is in progress")
        return 1
    state = files.read_json(ROOT / "state" / "state.json", {})
    # data = llmjson.parse(answer_text)
    log("run: nothing to do yet")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="excession")
    ap.add_argument("cmd", choices=["run"])
    a = ap.parse_args(argv)
    return {"run": run}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())

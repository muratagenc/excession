# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""excession 0.1 compiler pipeline: lex -> parse -> check -> Python AST -> execute."""
from __future__ import annotations

import io
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from pathlib import Path

from typing import TYPE_CHECKING

from excession.diagnostics import Diagnostic, ExcessionError
from excession.runtime import make_runtime_env, map_python_exception

if TYPE_CHECKING:
    from excession.checker import CheckResult


def generate_python_ast(checked):  # noqa: ANN001 - lazy (D-051): a cache hit never imports the code generator
    from excession.codegen import generate_python_ast as gen

    return gen(checked)


@dataclass
class RunResult:
    ok: bool
    stdout: str = ""
    diagnostics: list[Diagnostic] = field(default_factory=list)
    sources: dict[str, str] = field(default_factory=dict)

    def render_errors(self, fmt: str = "text") -> str:
        if fmt == "json":
            return "\n".join(d.to_json_line() for d in self.diagnostics)
        return "\n\n".join(d.render_text(self.sources) for d in self.diagnostics)


def check_source(source: str, file: str = "<input>") -> tuple["CheckResult | None", list[Diagnostic]]:
    """Lex, parse, and statically check `source`. Never executes code."""
    from excession.checker import check
    from excession.parser import parse

    try:
        _stream, program = parse(source, file)
        checked = check(program, source)
        return checked, []
    except ExcessionError as exc:
        return None, exc.diagnostics


def run_source(source: str, file: str = "<input>", *, capture_stdout: bool = False, cache: bool = False) -> RunResult:
    """Compile and execute excession source. Never leaks Python tracebacks (D-013, D-041).

    `cache=True` (used by `exc run`) reuses the compiled code of an unchanged program (D-051, compcache)."""
    sources = {file: source}
    code_obj = None
    cdir = key = None
    if cache:
        from excession import compcache

        cdir = compcache.cache_dir()
        if cdir is not None:
            key = compcache.cache_key(source, file)
            code_obj = compcache.load(key, cdir)
    if code_obj is None:
        checked, diags = check_source(source, file)
        if diags or checked is None:
            return RunResult(ok=False, diagnostics=diags, sources=sources)
        py_ast = generate_python_ast(checked)
        code_obj = compile(py_ast, filename=file, mode="exec")
        if cdir is not None and key is not None:
            compcache.store(key, cdir, code_obj)
    env = make_runtime_env()

    buf = io.StringIO() if capture_stdout else None
    try:
        if buf is not None:
            with redirect_stdout(buf):
                exec(code_obj, env, env)
        else:
            exec(code_obj, env, env)
    except ExcessionError as exc:
        return RunResult(
            ok=False,
            stdout=buf.getvalue() if buf is not None else "",
            diagnostics=exc.diagnostics,
            sources=sources,
        )
    except Exception as exc:
        diag = map_python_exception(exc, file)
        return RunResult(
            ok=False,
            stdout=buf.getvalue() if buf is not None else "",
            diagnostics=[diag],
            sources=sources,
        )

    return RunResult(
        ok=True,
        stdout=buf.getvalue() if buf is not None else "",
        diagnostics=[],
        sources=sources,
    )


def read_source_file(path: str | Path) -> tuple[str, str] | Diagnostic:
    p = Path(path)
    if not p.exists():
        return Diagnostic(
            code="E006",
            message=f"Could not find file `{path}`.",
            spans=[],
            notes=["Check the file path and make sure it ends with `.exc` (or the older `.exc`)."],
        )
    return str(path), p.read_text(encoding="utf-8")


def check_file(path: str | Path) -> RunResult:
    loaded = read_source_file(path)
    if isinstance(loaded, Diagnostic):
        return RunResult(ok=False, diagnostics=[loaded])
    file, src = loaded
    _checked, diags = check_source(src, file)
    return RunResult(ok=(len(diags) == 0), diagnostics=diags, sources={file: src})


def run_file(path: str | Path, *, capture_stdout: bool = False, cache: bool = True) -> RunResult:
    loaded = read_source_file(path)
    if isinstance(loaded, Diagnostic):
        return RunResult(ok=False, diagnostics=[loaded])
    file, src = loaded
    return run_source(src, file, capture_stdout=capture_stdout, cache=cache)

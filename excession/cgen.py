# Copyright 2026 Murat A. Genc. Apache-2.0.
"""native-1 (D-055): Excession -> C99 for the native subset.

Semantics are the bootstrap (Python-hosted) path's, exactly:
- Int is checked Int64 (E030), `div` floors, `mod` takes the divisor's sign, zero divisors stop (E031).
- Float is IEEE double; the C file is compiled with -ffp-contract=off (no FMA contraction), never fast-math.
- Floats print as Python's shortest round-trip `repr` (`xb_float`).
- D-033 value semantics: lists/records are copied on every binding, argument, return and loop element, with the
  same elisions as codegen (fresh values; read-only callees, D-051).
- Any runtime error, or any case where C could differ from Python (math domain, Int range of math.floor),
  stops the native program with exit status 1. `exc` then replays the program on the bootstrap path, so the
  user sees the exact same output and diagnostic (native.py). Native code never prints a different answer.
- Memory: a bump arena. A loop body whose allocations provably cannot escape (region_safe) releases its arena
  memory at the end of every iteration (B3 trees, B4 `var perm = perm1`).
Anything outside the subset raises NotNative; the program then runs on the bootstrap path (shown by --verbose).
"""
from __future__ import annotations

from excession.ast_nodes import (
    AssignStmt, BinaryOp, BoolLit, CallExpr, Expr, ExprStmt, FieldExpr, FloatLit, FnDecl, ForStmt, Ident, IfStmt,
    IndexExpr, IntLit, LetStmt, ListLit, RangeExpr, RecordDecl, ReturnStmt, StrLit, TrailingIfStmt, UnaryOp,
    UsePythonStmt, WhileStmt,
)
from excession.checker import CheckResult, Ty

INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
SCALAR = frozenset({"Int", "Float", "Bool"})
# math functions with a C libm twin that gives the same double on the same machine; domain errors stop natively.
MATH_F1 = {"sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "exp", "log", "log10", "log2", "fabs"}
MATH_F2 = {"atan2", "hypot"}
MATH_TO_INT = {"floor", "ceil"}
MATH_CONST = {"pi": "3.141592653589793", "e": "2.718281828459045", "tau": "6.283185307179586"}
ARITH = {"+": "add", "-": "sub", "*": "mul"}
LIST_MUTATORS = frozenset({"append", "pop"})


class NotNative(Exception):
    """The program uses something the native back end does not compile yet (reason in str())."""


def _id(prefix: str, name: str) -> str:
    out = []
    for ch in name:
        out.append(ch if (ch.isascii() and (ch.isalnum() or ch == "_")) else f"_u{ord(ch):x}_")
    return prefix + "".join(out)


def c_str(s: str) -> str:
    """C string literal; every byte outside a safe ASCII set is an octal escape (no trigraphs, no injection)."""
    data = s.encode("utf-8")
    if b"\0" in data:
        raise NotNative("text containing a NUL character")
    safe = set(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,:;!_-+*/=<>()[]{}#&%$@^~|'`")
    return '"' + "".join(chr(b) if b in safe else f"\\{b:03o}" for b in data) + '"'


def c_float(v: float) -> str:
    if v != v or v in (float("inf"), float("-inf")):
        raise NotNative("non-finite float literal")
    return f"({v.hex()})" if v != 0.0 or str(v)[0] != "-" else "(-0.0)"


def c_int(v: int) -> str:
    if v == INT64_MIN:
        return "(-INT64_C(9223372036854775807)-1)"
    return f"INT64_C({v})"


def _walk(node: object):
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, list):
            stack.extend(n)
            continue
        if n is None or isinstance(n, (str, int, float, bool)):
            continue
        yield n
        fields = getattr(n, "__dataclass_fields__", None)
        if fields:
            for f in fields:
                if f in ("span",):
                    continue
                stack.append(getattr(n, f))


def _root(expr: Expr) -> str | None:
    while isinstance(expr, (FieldExpr, IndexExpr)):
        expr = expr.target
    return expr.name if isinstance(expr, Ident) else None


RUNTIME_C = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdbool.h>
#include <inttypes.h>
#if !defined(__GNUC__) && !defined(__clang__)
#define __builtin_expect(x, y) (x)
#define XUNUSED
#else
#define XUNUSED __attribute__((unused))  /* runtime helpers a program may not use: clean under -Wall -Werror */
#endif
typedef union { int64_t i; double f; void *p; } XV;
typedef struct { int64_t len, cap; XV *d; } XL;
static const char *const *XLOCP;
static void xfail(int code, int loc) {
  fflush(stdout);
  fprintf(stderr, "error[E%03d]: stopped at %s (run the program with `exc` for the full message)\n", code, XLOCP[loc]);
  exit(1);
}
/* ---- bump arena with LIFO marks (D-055; native-2b: pointer bump, D-059) ---- */
static char **xa_ch; static size_t *xa_cap; static int xa_n, xa_ci; static char *xa_p, *xa_end;
typedef struct { int ci; char *p, *end; } XMark;
XUNUSED static void xa_grow(size_t n) {
  int nx = xa_p == NULL ? 0 : xa_ci + 1;
  size_t want = (size_t)1 << 20; int k = nx < 8 ? nx : 8; want <<= k; if (want < n) want = n;
  if (nx < xa_n) {
    if (xa_cap[nx] < n) { free(xa_ch[nx]); xa_ch[nx] = (char *)malloc(want); xa_cap[nx] = want; }
  } else {
    xa_ch = (char **)realloc(xa_ch, sizeof(char *) * (size_t)(xa_n + 1));
    xa_cap = (size_t *)realloc(xa_cap, sizeof(size_t) * (size_t)(xa_n + 1));
    if (!xa_ch || !xa_cap) { fflush(stdout); fputs("error: out of memory\n", stderr); exit(1); }
    xa_ch[xa_n] = (char *)malloc(want); xa_cap[xa_n] = want; xa_n++;
  }
  if (!xa_ch[nx]) { fflush(stdout); fputs("error: out of memory\n", stderr); exit(1); }
  xa_ci = nx; xa_p = xa_ch[nx]; xa_end = xa_p + xa_cap[nx];
}
static inline void *xalloc(size_t n) {
  n = (n + 15) & ~(size_t)15;
  if (__builtin_expect(n > (size_t)(xa_end - xa_p), 0)) xa_grow(n);
  void *p = xa_p; xa_p += n; return p;
}
static inline XMark xmark(void) { XMark m; m.ci = xa_ci; m.p = xa_p; m.end = xa_end; return m; }
static inline void xrelease(XMark m) { xa_ci = m.ci; xa_p = m.p; xa_end = m.end; }
/* ---- checked Int64 (E030/E031) ---- */
#if defined(__GNUC__) || defined(__clang__)
static inline int64_t xadd(int64_t a, int64_t b, int l) { int64_t r; if (__builtin_add_overflow(a, b, &r)) xfail(30, l);
  return r; }
static inline int64_t xsub(int64_t a, int64_t b, int l) { int64_t r; if (__builtin_sub_overflow(a, b, &r)) xfail(30, l);
  return r; }
static inline int64_t xmul(int64_t a, int64_t b, int l) { int64_t r; if (__builtin_mul_overflow(a, b, &r)) xfail(30, l);
  return r; }
#else
static inline int64_t xadd(int64_t a, int64_t b, int l) { if ((b > 0 && a > INT64_MAX - b) || (b < 0 && a < INT64_MIN - b)) xfail(30, l);
  return a + b; }
static inline int64_t xsub(int64_t a, int64_t b, int l) { if ((b < 0 && a > INT64_MAX + b) || (b > 0 && a < INT64_MIN + b)) xfail(30, l);
  return a - b; }
static inline int64_t xmul(int64_t a, int64_t b, int l) {  /* CERT INT32-C pattern */
  if (a > 0) { if (b > 0) { if (a > INT64_MAX / b) xfail(30, l); } else { if (b < INT64_MIN / a) xfail(30, l); } }
  else { if (b > 0) { if (a < INT64_MIN / b) xfail(30, l); } else { if (a != 0 && b < INT64_MAX / a) xfail(30, l); } }
  return a * b;
}
#endif
static inline int64_t xneg(int64_t a, int l) { if (a == INT64_MIN) xfail(30, l);
  return -a; }
static inline int64_t xabs(int64_t a, int l) { if (a == INT64_MIN) xfail(30, l);
  return a < 0 ? -a : a; }
static inline int64_t xdiv(int64_t a, int64_t b, int l) {
  if (b == 0) xfail(31, l);
  if (a == INT64_MIN && b == -1) xfail(30, l);
  int64_t q = a / b;
  if ((a % b != 0) && ((a < 0) != (b < 0))) q--;
  return q;
}
static inline int64_t xmod(int64_t a, int64_t b, int l) {
  if (b == 0) xfail(31, l);
  if (b == -1) return 0;
  int64_t r = a % b; if (r != 0 && ((r < 0) != (b < 0))) r += b; return r;
}
/* native-2 (D-057): b == +-0.0 tested as one integer branch on the bits (measured: ucomisd's jp+je pair cost B2 ~9%) */
static inline double xfdiv(double a, double b, int l) {
  double r = a / b; uint64_t u; memcpy(&u, &b, sizeof u); if (__builtin_expect((u << 1) == 0, 0)) xfail(31, l);
  return r; }
/* math.sqrt fails only for x < 0 (-0.0 -> -0.0, nan -> nan, inf -> inf, as in Python); measured B1 -9% vs xm1 */
static inline double xsqrt(double a, int l) { if (__builtin_expect(a < 0.0, 0)) xfail(51, l);
  return sqrt(a); }
static inline double xm1(double r, double a, int l) { if ((isnan(r) && !isnan(a)) || (isinf(r) && isfinite(a))) xfail(51, l);
  return r; }
static inline double xm2(double r, double a, double b, int l) {
  if ((isnan(r) && !isnan(a) && !isnan(b)) || (isinf(r) && isfinite(a) && isfinite(b))) xfail(51, l);
  return r; }
static inline int64_t xfloor_i(double r, int l) { if (!(r >= -9223372036854775808.0 && r < 9223372036854775808.0)) xfail(51, l);
  return (int64_t)r; }
/* ---- lists ---- */
static inline XL *xl_new(int64_t cap) {
  /* header and first items in one arena block (one bump instead of two) */
  XL *l = (XL *)xalloc(sizeof(XL) + sizeof(XV) * (size_t)cap); l->len = 0; l->cap = cap;
  l->d = cap ? (XV *)(void *)((char *)l + sizeof(XL)) : NULL; return l; }
static inline void xl_push(XL *l, XV v) {
  if (l->len == l->cap) { int64_t nc = l->cap ? l->cap * 2 : 4; XV *nd = (XV *)xalloc(sizeof(XV) * (size_t)nc);
    if (l->len) memcpy(nd, l->d, sizeof(XV) * (size_t)l->len);
    l->d = nd; l->cap = nc; }
  l->d[l->len++] = v;
}
static inline XV xl_pop(XL *l, int loc) { if (l->len == 0) xfail(50, loc); return l->d[--l->len]; }
/* native-2b (D-059): list header + items inside an enclosing record's block (one bump per record) */
static inline XL *xl_in(char *m, int64_t n) { XL *l = (XL *)(void *)m; l->len = n; l->cap = n;
  l->d = n ? (XV *)(void *)(l + 1) : NULL; return l; }
static inline XL *xl_copy(const XL *s) { XL *l = xl_new(s->len); if (s->len) memcpy(l->d, s->d, sizeof(XV) * (size_t)s->len); l->len = s->len; return l; }
static inline XV *xat(XL *l, int64_t i, int loc) { if ((uint64_t)i >= (uint64_t)l->len) xfail(50, loc); return &l->d[i]; }
static inline XV xvi(int64_t v) { XV x; x.i = v; return x; }
static inline XV xvf(double v) { XV x; x.f = v; return x; }
static inline XV xvp(const void *v) { XV x; x.p = (void *)v; return x; }
/* ---- text ---- */
typedef struct { char *s; size_t len, cap; } XB;
static XB xs;   /* scratch builder: print lines and interpolated text */
XUNUSED static void xb_need(XB *b, size_t n) {
  if (b->len + n + 1 > b->cap) { size_t c = b->cap ? b->cap : 256; while (c < b->len + n + 1) c *= 2;
    b->s = (char *)realloc(b->s, c); if (!b->s) { fputs("error: out of memory\n", stderr); exit(1); } b->cap = c; } }
static inline void xb_put(XB *b, const char *s, size_t n) { xb_need(b, n); memcpy(b->s + b->len, s, n); b->len += n; }
static inline void xb_puts(XB *b, const char *s) { xb_put(b, s, strlen(s)); }
XUNUSED static void xb_int(XB *b, int64_t v) { char t[32]; int n = snprintf(t, sizeof t, "%" PRId64, v); xb_put(b, t, (size_t)n); }
XUNUSED static void xb_bool(XB *b, int64_t v) { xb_puts(b, v ? "true" : "false"); }
/* Python repr(float): shortest round-trip digits; fixed notation for 1e-4 <= |v| < 1e16, else d.ddde+XX. */
XUNUSED static void xb_float(XB *b, double v) {
  if (isnan(v)) { xb_puts(b, "nan"); return; }
  if (isinf(v)) { xb_puts(b, v < 0 ? "-inf" : "inf"); return; }
  char buf[48]; int p;
  for (p = 1; p <= 17; p++) { snprintf(buf, sizeof buf, "%.*e", p - 1, v); if (strtod(buf, NULL) == v) break; }
  char dig[24]; int nd = 0; const char *q = buf; int neg = 0;
  if (*q == '-') { neg = 1; q++; }
  for (; *q && *q != 'e'; q++) if (*q >= '0' && *q <= '9') dig[nd++] = *q;
  int e = atoi(q + 1);
  while (nd > 1 && dig[nd - 1] == '0') nd--;
  char out[64]; int o = 0;
  if (neg) out[o++] = '-';
  if (e >= -5 + 1 && e < 16) {
    int dp = e + 1;
    if (dp <= 0) { out[o++] = '0'; out[o++] = '.'; for (int i = 0; i < -dp; i++) out[o++] = '0'; for (int i = 0; i < nd; i++) out[o++] = dig[i]; }
    else if (dp >= nd) { for (int i = 0; i < nd; i++) out[o++] = dig[i]; for (int i = nd; i < dp; i++) out[o++] = '0'; out[o++] = '.'; out[o++] = '0'; }
    else { for (int i = 0; i < dp; i++) out[o++] = dig[i]; out[o++] = '.'; for (int i = dp; i < nd; i++) out[o++] = dig[i]; }
  } else {
    out[o++] = dig[0];
    if (nd > 1) { out[o++] = '.'; for (int i = 1; i < nd; i++) out[o++] = dig[i]; }
    o += snprintf(out + o, sizeof out - (size_t)o, "e%c%02d", e < 0 ? '-' : '+', e < 0 ? -e : e);
  }
  xb_put(b, out, (size_t)o);
}
static inline void xb_str(XB *b, const char *s) { xb_puts(b, s); }
XUNUSED static const char *xb_dup(XB *b) { char *s = (char *)xalloc(b->len + 1); memcpy(s, b->s, b->len); s[b->len] = 0; return s; }
XUNUSED static const char *xstrcat2(const char *a, const char *b) {
  size_t na = strlen(a), nb = strlen(b); char *s = (char *)xalloc(na + nb + 1);
  memcpy(s, a, na); memcpy(s + na, b, nb); s[na + nb] = 0; return s; }
static inline void xprint_line(void) { xb_put(&xs, "\n", 1); fwrite(xs.s, 1, xs.len, stdout); xs.len = 0; }
"""


class CGen:
    def __init__(self, checked: CheckResult, file: str) -> None:
        from excession.codegen import CodeGenerator

        self.ck = checked
        self.file = file
        pyg = CodeGenerator(checked)
        self.readonly_fns: set[str] = set(pyg.readonly_fns)
        self.records = checked.records
        self.fns = checked.functions
        self.math_alias: str | None = None
        self.locs: list[str] = []
        self.helpers: list[str] = []
        self.protos: list[str] = []
        self.helper_done: set[str] = set()
        self.tmp_n = 0
        self.globals_decl: list[str] = []
        self.global_names: set[str] = set()
        self.fn_local_ok: set[str] = set()   # names safe to return without copy (locals of current fn)
        self.cur_params: set[str] = set()
        self.region_loops = 0
        self.scalar_fns: set[str] = set()
        self.frozen: set[str] = set()
        self.consts: list[str] = []

    # ---------- types ----------
    def ty(self, e: Expr) -> Ty:
        t = self.ck.expr_types.get(id(e))
        if t is None:
            raise NotNative(f"no type for {type(e).__name__}")
        return t

    def ctype(self, t: Ty) -> str:
        k = t.kind
        if k == "Int":
            return "int64_t"
        if k == "Float":
            return "double"
        if k == "Bool":
            return "bool"
        if k == "Str":
            return "const char *"
        if k == "List":
            return "XL *"
        if k == "Record":
            return f"{_id('R_', t.arg)} *"
        raise NotNative(f"type {t.spec_name()}")

    def slot(self, elem: Ty | None, xv: str) -> str:
        """Read a typed value out of an XV lvalue expression."""
        if elem is None:
            raise NotNative("list of unknown items")
        k = elem.kind
        if k == "Int":
            return f"({xv}).i"
        if k == "Bool":
            return f"(bool)({xv}).i"
        if k == "Float":
            return f"({xv}).f"
        return f"(({self.ctype(elem)})({xv}).p)"

    def box(self, elem: Ty, c: str) -> str:
        k = elem.kind
        if k in ("Int", "Bool"):
            return f"xvi({c})"
        if k == "Float":
            return f"xvf({c})"
        self.ctype(elem)
        return f"xvp({c})"

    def slot_field(self, elem: Ty) -> str:
        return {"Int": "i", "Bool": "i", "Float": "f"}.get(elem.kind, "p")

    def expect(self, e: Expr, want: Ty | None) -> None:
        """A value flowing into a typed slot must have exactly that type natively (math results are checked at
        run time by the bootstrap path, E052; never convert silently)."""
        if want is None:
            return
        got = self.ty(e)
        if got.kind != want.kind or (got.kind == "Record" and got.arg != want.arg):
            if not (got.kind == "List" and want.kind == "List"):
                raise NotNative(f"{got.spec_name()} value where {want.spec_name()} is expected")

    def loc(self, node) -> int:
        sp = node.span
        self.locs.append(f"{self.file}:{sp.line}:{sp.col}")
        return len(self.locs) - 1

    def tmp(self) -> str:
        self.tmp_n += 1
        return f"t{self.tmp_n}"

    # ---------- helpers: copy and format per type ----------
    def tkey(self, t: Ty) -> str:
        if t.kind == "List":
            return "L_" + self.tkey(t.elem) if t.elem is not None else "L_U"
        if t.kind == "Record":
            return _id("R_", t.arg)
        return t.kind

    def copy_fn(self, t: Ty) -> str | None:
        """C function copying a value of type t (None = no copy needed)."""
        if t.kind in SCALAR or t.kind == "Str":
            return None
        if t.kind == "List":
            if t.elem is None or t.elem.kind in ("Unknown",):
                return "xl_copy"
            inner = self.copy_fn(t.elem)
            if inner is None:
                return "xl_copy"
            name = "cp_" + self.tkey(t)
            if name not in self.helper_done:
                self.helper_done.add(name)
                self.protos.append(f"static XL *{name}(const XL *s);")
                self.helpers.append(
                    f"static XL *{name}(const XL *s) {{ XL *l = xl_new(s->len); l->len = s->len;\n"
                    f"  for (int64_t i = 0; i < s->len; i++) l->d[i].p = (void *){inner}("
                    f"({self.ctype(t.elem)})s->d[i].p);\n  return l; }}")
            return name
        if t.kind == "Record":
            rn = _id("R_", t.arg)
            name = "cp_" + rn
            if name not in self.helper_done:
                self.helper_done.add(name)
                self.protos.append(f"static {rn} *{name}(const {rn} *s);")
                lines = [f"static {rn} *{name}(const {rn} *s) {{ {rn} *r = ({rn} *)xalloc(sizeof *r); *r = *s;"]
                rec = self.records[t.arg]
                for fname in rec.field_order:
                    fn = self.copy_fn(rec.fields[fname])
                    if fn is not None:
                        lines.append(f"  r->{_id('v_', fname)} = {fn}(s->{_id('v_', fname)});")
                lines.append("  return r; }")
                self.helpers.append("\n".join(lines))
            return name
        raise NotNative(f"copy of {t.spec_name()}")

    def fmt_fn(self, t: Ty) -> str:
        k = t.kind
        if k == "Int":
            return "xb_int"
        if k == "Float":
            return "xb_float"
        if k == "Bool":
            return "xb_bool"
        if k == "Str":
            return "xb_str"
        if k == "List":
            name = "fmt_" + self.tkey(t)
            if name not in self.helper_done:
                self.helper_done.add(name)
                self.protos.append(f"static void {name}(XB *b, const XL *l);")
                if t.elem is None or t.elem.kind == "Unknown":
                    body = '  if (l->len) xfail(51, 0);\n  xb_puts(b, "[]");'
                else:
                    inner = self.fmt_fn(t.elem)
                    body = (f'  xb_puts(b, "[");\n  for (int64_t i = 0; i < l->len; i++) {{ if (i) xb_puts(b, ", "); '
                            f'{inner}(b, {self.slot(t.elem, "l->d[i]")}); }}\n  xb_puts(b, "]");')
                self.helpers.append(f"static void {name}(XB *b, const XL *l) {{\n{body}\n}}")
            return name
        if k == "Record":
            rn = _id("R_", t.arg)
            name = "fmt_" + rn
            if name not in self.helper_done:
                self.helper_done.add(name)
                self.protos.append(f"static void {name}(XB *b, const {rn} *r);")
                rec = self.records[t.arg]
                parts = [f"  xb_puts(b, {c_str(t.arg + '(')});"]
                for i, fname in enumerate(rec.field_order):
                    sep = ", " if i else ""
                    parts.append(f"  xb_puts(b, {c_str(sep + fname + ': ')});")
                    parts.append(f"  {self.fmt_fn(rec.fields[fname])}(b, r->{_id('v_', fname)});")
                parts.append('  xb_puts(b, ")");')
                self.helpers.append(f"static void {name}(XB *b, const {rn} *r) {{\n" + "\n".join(parts) + "\n}")
            return name
        raise NotNative(f"printing {t.spec_name()}")

    # ---------- freshness / copies ----------
    def is_fresh(self, e: Expr) -> bool:
        if isinstance(e, ListLit):
            return True
        if isinstance(e, CallExpr) and isinstance(e.callee, Ident):
            return e.callee.name in self.fns or e.callee.name in self.records
        return False

    def copied(self, e: Expr, c: str) -> str:
        t = self.ty(e)
        if t.kind in SCALAR or t.kind == "Str" or self.is_fresh(e):
            return c
        fn = self.copy_fn(t)
        return c if fn is None else f"{fn}({c})"

    # ---------- expressions: (pre-statements, C expression) ----------
    def seq(self, parts: list[tuple[list[str], str, Expr]]) -> tuple[list[str], list[str]]:
        """Combine sub-expressions keeping left-to-right order of anything with side effects (user calls)."""
        pre: list[str] = []
        cs: list[str] = []
        for pp, c, e in parts:
            if pp:
                for i, (prev, pe) in enumerate(zip(cs, [p[2] for p in parts])):
                    if not prev.startswith("t") or not prev[1:].isdigit():
                        t = self.tmp()
                        pre.append(f"{self.ctype(self.ty(pe))} {t} = {prev};")
                        cs[i] = t
                pre.extend(pp)
            cs.append(c)
        return pre, cs

    def ex(self, e: Expr) -> tuple[list[str], str]:
        if isinstance(e, IntLit):
            if not INT64_MIN <= e.value <= INT64_MAX:
                raise NotNative("Int literal out of range")
            return [], c_int(e.value)
        if isinstance(e, FloatLit):
            return [], c_float(e.value)
        if isinstance(e, BoolLit):
            return [], "true" if e.value else "false"
        if isinstance(e, StrLit):
            if all(isinstance(p, str) for p in e.parts):
                return [], c_str("".join(e.parts))  # type: ignore[arg-type]
            pre, lines = self.build_text(e.parts)
            t = self.tmp()
            return pre + lines + [f"const char *{t} = xb_dup(&xs);"], t
        if isinstance(e, Ident):
            if e.name in self.records or e.name in self.fns or e.name == self.math_alias:
                raise NotNative(f"`{e.name}` used as a value")
            self.ctype(self.ty(e))
            return [], _id("v_", e.name)
        if isinstance(e, ListLit):
            t = self.ty(e)
            elem = t.elem
            if not e.items:
                return [], "xl_new(0)"
            parts = [(*self.ex(it), it) for it in e.items]
            pre, cs = self.seq(parts)
            tl = self.tmp()
            pre.append(f"XL *{tl} = xl_new({len(cs)});")
            for it, c in zip(e.items, cs):
                pre.append(f"xl_push({tl}, {self.box(elem, self.copied(it, c))});")
            return pre, tl
        if isinstance(e, UnaryOp):
            pre, c = self.ex(e.operand)
            if e.op == "not":
                return pre, f"(!{c})"
            k = self.ty(e.operand).kind
            if k == "Int":
                return pre, f"xneg({c}, {self.loc(e)})"
            if k == "Float":
                return pre, f"(-{c})"
            raise NotNative(f"unary {e.op} on {k}")
        if isinstance(e, BinaryOp):
            return self.ex_binary(e)
        if isinstance(e, IndexExpr):
            tt = self.ty(e.target)
            if tt.kind != "List":
                raise NotNative(f"indexing {tt.kind}")
            if self.ty(e.index).kind != "Int":
                raise NotNative("non-Int index")
            pre, (cl, ci) = self.seq([(*self.ex(e.target), e.target), (*self.ex(e.index), e.index)])
            return pre, self.slot(tt.elem, f"*xat({cl}, {ci}, {self.loc(e)})")
        if isinstance(e, FieldExpr):
            if isinstance(e.target, Ident) and e.target.name == self.math_alias:
                if e.field in MATH_CONST:
                    return [], f"({MATH_CONST[e.field]})"
                raise NotNative(f"math.{e.field}")
            tt = self.ty(e.target)
            if tt.kind != "Record":
                raise NotNative(f"field of {tt.kind}")
            pre, c = self.ex(e.target)
            return pre, f"({c})->{_id('v_', e.field)}"
        if isinstance(e, CallExpr):
            return self.ex_call(e)
        raise NotNative(type(e).__name__)

    def num(self, e: Expr, c: str, want: str) -> str:
        k = self.ty(e).kind
        if k == want:
            return c
        if k == "Int" and want == "Float":
            return f"((double)({c}))"
        raise NotNative(f"{k} where {want} expected")

    def ex_binary(self, e: BinaryOp) -> tuple[list[str], str]:
        op = e.op
        lk, rk = self.ty(e.left).kind, self.ty(e.right).kind
        lpre, lc = self.ex(e.left)
        rpre, rc = self.ex(e.right)
        if op in ("and", "or"):
            if not rpre:
                return lpre, f"({lc} {'&&' if op == 'and' else '||'} {rc})"
            t = self.tmp()
            cond = t if op == "and" else f"!{t}"
            return lpre + [f"bool {t} = {lc};", f"if ({cond}) {{"] + rpre + [f"{t} = {rc};", "}"], t
        pre, (lc, rc) = self.seq([(lpre, lc, e.left), (rpre, rc, e.right)])
        if op in ("==", "!=", "<", "<=", ">", ">="):
            if lk == rk and lk in SCALAR:
                return pre, f"({lc} {op} {rc})"
            if lk == rk == "Str":
                return pre, f"(strcmp({lc}, {rc}) {op} 0)"
            raise NotNative(f"comparing {lk} with {rk}")
        if lk == rk == "Str" and op == "+":
            return pre, f"xstrcat2({lc}, {rc})"
        if lk not in ("Int", "Float") or rk not in ("Int", "Float"):
            raise NotNative(f"{lk} {op} {rk}")
        L = self.loc(e)
        if op in ("div", "mod"):
            if lk == rk == "Int":
                return pre, f"x{op}({lc}, {rc}, {L})"
            raise NotNative(f"Float {op}")
        if op == "/":
            return pre, f"xfdiv({self.num(e.left, lc, 'Float')}, {self.num(e.right, rc, 'Float')}, {L})"
        if op in ("+", "-", "*"):
            if lk == rk == "Int":
                return pre, f"x{ARITH[op]}({lc}, {rc}, {L})"
            return pre, f"({self.num(e.left, lc, 'Float')} {op} {self.num(e.right, rc, 'Float')})"
        raise NotNative(f"operator {op}")

    def build_text(self, parts: list) -> tuple[list[str], list[str]]:
        """Emit pre-statements + xs-builder lines that append the parts (text and interpolated values)."""
        exprs = [p for p in parts if not isinstance(p, str)]
        pre, cs = self.seq([(*self.ex(x), x) for x in exprs])
        lines = ["xs.len = 0;"]
        it = iter(cs)
        for p, x in zip(parts, [None if isinstance(p, str) else p for p in parts]):
            if isinstance(p, str):
                if p:
                    lines.append(f"xb_put(&xs, {c_str(p)}, {len(p.encode('utf-8'))});")
            else:
                lines.append(f"{self.fmt_fn(self.ty(x))}(&xs, {next(it)});")
        return pre, lines

    def ex_call(self, e: CallExpr) -> tuple[list[str], str]:
        cal = e.callee
        if isinstance(cal, Ident):
            name = cal.name
            if name in self.records:
                rec = self.records[name]
                vals: dict[str, Expr] = {}
                for i, a in enumerate(e.args):
                    vals[a.name if a.name is not None else rec.field_order[i]] = a.value
                if set(vals) != set(rec.field_order):
                    raise NotNative("record construction")
                order = [vals[f] for f in rec.field_order]
                for f, v in zip(rec.field_order, order):
                    self.expect(v, rec.fields[f])
                rn = _id("R_", name)
                shared = self.shared_record(name, rn, order)
                if shared is not None:
                    return [], shared
                # native-2b (D-059): list-literal fields live in the record's own block (one bump, not 1 + n)
                parts: list[tuple[list[str], str, Expr]] = []
                for v in order:
                    if isinstance(v, ListLit):
                        parts.extend((*self.ex(it), it) for it in v.items)
                    else:
                        parts.append((*self.ex(v), v))
                pre, cs = self.seq(parts)
                t = self.tmp()
                size = f"sizeof({rn})" + "".join(f" + sizeof(XL) + {len(v.items)} * sizeof(XV)"
                                                 for v in order if isinstance(v, ListLit))
                if size == f"sizeof({rn})":
                    pre.append(f"{rn} *{t} = ({rn} *)xalloc(sizeof({rn}));")
                else:
                    tm = self.tmp()
                    pre.append(f"char *{tm} = (char *)xalloc({size});")
                    pre.append(f"{rn} *{t} = ({rn} *)(void *){tm};")
                    pre.append(f"{tm} += sizeof({rn});")
                k = 0
                for fname, v in zip(rec.field_order, order):
                    if isinstance(v, ListLit):
                        n = len(v.items)
                        tl = self.tmp()
                        pre.append(f"XL *{tl} = xl_in({tm}, {n}); {tm} += sizeof(XL) + {n} * sizeof(XV);")
                        elem = self.ty(v).elem
                        for i, it in enumerate(v.items):
                            pre.append(f"{tl}->d[{i}] = {self.box(elem, self.copied(it, cs[k]))};")
                            k += 1
                        pre.append(f"{t}->{_id('v_', fname)} = {tl};")
                    else:
                        pre.append(f"{t}->{_id('v_', fname)} = {self.copied(v, cs[k])};")
                        k += 1
                return pre, t
            if name in self.fns:
                fi = self.fns[name]
                if any(a.name is not None for a in e.args):
                    raise NotNative("named arguments to a function")
                for a, pt in zip(e.args, fi.param_types):
                    self.expect(a.value, pt)
                pre, cs = self.seq([(*self.ex(a.value), a.value) for a in e.args])
                if name not in self.readonly_fns:
                    cs = [self.copied(a.value, c) for a, c in zip(e.args, cs)]
                call = f"{_id('f_', name)}({', '.join(cs)})"
                rt = fi.return_type
                if rt is None or rt.kind == "Void":
                    return pre + [f"{call};"], "/*void*/"
                t = self.tmp()
                return pre + [f"{self.ctype(rt)} {t} = {call};"], t
            if name in ("abs", "min", "max"):
                pre, cs = self.seq([(*self.ex(a.value), a.value) for a in e.args])
                ks = {self.ty(a.value).kind for a in e.args}
                if len(ks) != 1 or not ks <= {"Int", "Float"}:
                    raise NotNative(f"{name} on {ks}")
                k = ks.pop()
                if name == "abs" and len(cs) == 1:
                    return pre, (f"xabs({cs[0]}, {self.loc(e)})" if k == "Int" else f"fabs({cs[0]})")
                if name in ("min", "max") and len(cs) == 2:
                    t1, t2 = self.tmp(), self.tmp()
                    ct = self.ctype(self.ty(e.args[0].value))
                    rel = "<=" if name == "min" else ">="
                    return pre + [f"{ct} {t1} = {cs[0]};", f"{ct} {t2} = {cs[1]};"], f"({t1} {rel} {t2} ? {t1} : {t2})"
                raise NotNative(name)
            raise NotNative(f"call to {name}")
        if isinstance(cal, FieldExpr):
            if isinstance(cal.target, Ident) and cal.target.name == self.math_alias:
                return self.ex_math(cal.field, e)
            tt = self.ty(cal.target)
            if tt.kind != "List":
                raise NotNative(f"method {cal.field} on {tt.kind}")
            m = cal.field
            if m in ("length", "is_empty") and not e.args:
                pre, c = self.ex(cal.target)
                return pre, (f"({c})->len" if m == "length" else f"(({c})->len == 0)")
            if m == "append" and len(e.args) == 1:
                a = e.args[0].value
                self.expect(a, tt.elem)
                pre, (cl, ca) = self.seq([(*self.ex(cal.target), cal.target), (*self.ex(a), a)])
                return pre + [f"xl_push({cl}, {self.box(tt.elem, self.copied(a, ca))});"], "/*void*/"
            if m == "pop" and not e.args:
                pre, c = self.ex(cal.target)
                t = self.tmp()
                return pre + [f"XV {t} = xl_pop({c}, {self.loc(e)});"], self.slot(tt.elem, t)
            raise NotNative(f"list method {m}")
        raise NotNative("call form")

    def ex_math(self, fn: str, e: CallExpr) -> tuple[list[str], str]:
        args = [a.value for a in e.args]
        for a in args:
            if self.ty(a).kind not in ("Int", "Float"):
                raise NotNative(f"math.{fn} argument")
        pre, cs = self.seq([(*self.ex(a), a) for a in args])
        ds = [self.num(a, c, "Float") for a, c in zip(args, cs)]
        L = self.loc(e)
        if fn == "sqrt" and len(ds) == 1:
            t = self.tmp()
            return pre + [f"double {t} = {ds[0]};"], f"xsqrt({t}, {L})"
        if fn in MATH_F1 and len(ds) == 1:
            t = self.tmp()
            return pre + [f"double {t} = {ds[0]};"], f"xm1({fn}({t}), {t}, {L})"
        if fn in MATH_F2 and len(ds) == 2:
            t1, t2 = self.tmp(), self.tmp()
            return pre + [f"double {t1} = {ds[0]};", f"double {t2} = {ds[1]};"], f"xm2({fn}({t1}, {t2}), {t1}, {t2}, {L})"
        if fn in MATH_TO_INT and len(ds) == 1:
            if self.ty(args[0]).kind == "Int":
                return pre, cs[0]
            return pre, f"xfloor_i({fn}({ds[0]}), {L})"
        raise NotNative(f"math.{fn}")

    # ---------- statements ----------
    def decl_type(self, st: LetStmt) -> Ty:
        t = self.ck.stmt_types.get(id(st)) or self.ty(st.value)
        if t.kind == "Any":
            t = self.any_type(st.value, st)
        return t

    def any_type(self, v: Expr, st) -> Ty:
        if isinstance(v, CallExpr) and isinstance(v.callee, FieldExpr) and isinstance(v.callee.target, Ident) \
                and v.callee.target.name == self.math_alias:
            from excession.checker import TY_FLOAT, TY_INT
            want = TY_INT if v.callee.field in MATH_TO_INT else TY_FLOAT
            if st is not None and st.type_ref is not None and st.type_ref.name != want.kind:
                raise NotNative("math result with a different annotation")
            return want
        if isinstance(v, FieldExpr) and isinstance(v.target, Ident) and v.target.name == self.math_alias:
            from excession.checker import TY_FLOAT
            return TY_FLOAT
        raise NotNative("Python value")

    def fix_any_types(self) -> None:
        """Give whitelisted math calls their real types so the rest of the emitter sees Float/Int."""
        for node in _walk(self.ck.program.stmts):
            if isinstance(node, (CallExpr, FieldExpr)):
                t = self.ck.expr_types.get(id(node))
                if t is not None and t.kind == "Any":
                    try:
                        self.ck.expr_types[id(node)] = self.any_type(node, None)
                    except NotNative:
                        pass
        # Re-type expressions built from math results (e.g. `math.sqrt(x) * 2.0`) by one bottom-up pass.
        changed = True
        while changed:
            changed = False
            for node in _walk(self.ck.program.stmts):
                if isinstance(node, BinaryOp) and self.ck.expr_types.get(id(node), None) is not None \
                        and self.ck.expr_types[id(node)].kind == "Any":
                    lk = self.ck.expr_types.get(id(node.left))
                    rk = self.ck.expr_types.get(id(node.right))
                    if lk and rk and lk.kind in ("Int", "Float") and rk.kind in ("Int", "Float"):
                        from excession.checker import TY_BOOL, TY_FLOAT, TY_INT
                        if node.op in ("==", "!=", "<", "<=", ">", ">=", "and", "or"):
                            nt = TY_BOOL
                        elif node.op == "/" or "Float" in (lk.kind, rk.kind):
                            nt = TY_FLOAT
                        else:
                            nt = TY_INT
                        self.ck.expr_types[id(node)] = nt
                        changed = True
        # `let hyp = math.sqrt(...)`: the binding (and every use of the name) gets the real type when all
        # `let`s of that name agree.
        names: dict[str, set[str]] = {}
        for node in _walk(self.ck.program.stmts):
            if isinstance(node, LetStmt):
                t = self.ck.stmt_types.get(id(node)) or self.ck.expr_types.get(id(node.value))
                names.setdefault(node.name, set()).add(
                    (self.ck.expr_types.get(id(node.value)) or t).kind if node.type_ref is None else "annotated")
        from excession.checker import TY_FLOAT, TY_INT
        fixed = {n: (TY_FLOAT if ks == {"Float"} else TY_INT) for n, ks in names.items() if ks in ({"Float"}, {"Int"})}
        for node in _walk(self.ck.program.stmts):
            if isinstance(node, Ident) and node.name in fixed:
                t = self.ck.expr_types.get(id(node))
                if t is not None and t.kind == "Any":
                    self.ck.expr_types[id(node)] = fixed[node.name]

    def find_frozen_records(self) -> None:
        """Record types no statement can change in place (native-2b, D-059). A value is changed in place only by an
        assignment or a list append/pop whose target path goes through it (`n.kids = ..`, `n.kids.append(..)`,
        `xs[0].x = ..`); every other use copies (D-033). Conservative: an untyped path freezes nothing."""
        bad: set[str] = set()
        for n in _walk(self.ck.program.stmts):
            if isinstance(n, AssignStmt):
                tgt = n.target
            elif isinstance(n, CallExpr) and isinstance(n.callee, FieldExpr) and n.callee.field in LIST_MUTATORS:
                tgt = n.callee.target
            else:
                continue
            for m in _walk(tgt):
                if not isinstance(m, Expr):
                    continue
                t = self.ck.expr_types.get(id(m))
                if t is None:
                    if isinstance(m, (FieldExpr, IndexExpr)):
                        self.frozen = set()
                        return
                elif t.kind == "Record":
                    bad.add(t.arg)
        self.frozen = set(self.records) - bad

    def shared_record(self, name: str, rn: str, order: list) -> str | None:
        """A construction of a frozen record whose fields are all literals (scalars, plain text, `[]`) is one
        static object shared by every evaluation: no allocation (B3's leaves). Values have no identity in Excession
        (D-033), so sharing is invisible; copies made of it are ordinary arena copies."""
        if name not in self.frozen:
            return None
        inits = []
        for v in order:
            if isinstance(v, IntLit) and INT64_MIN <= v.value <= INT64_MAX:
                inits.append(c_int(v.value))
            elif isinstance(v, FloatLit):
                inits.append(c_float(v.value))
            elif isinstance(v, BoolLit):
                inits.append("true" if v.value else "false")
            elif isinstance(v, StrLit) and all(isinstance(p, str) for p in v.parts):
                inits.append(c_str("".join(v.parts)))  # type: ignore[arg-type]
            elif isinstance(v, ListLit) and not v.items:
                k = f"XK{len(self.consts)}"
                self.consts.append(f"static XL {k} = {{0, 0, NULL}};")
                inits.append(f"&{k}")
            else:
                return None
        k = f"XK{len(self.consts)}"
        self.consts.append(f"static {rn} {k} = {{ {', '.join(inits) or '0'} }};")
        return f"(&{k})"

    def region_safe(self, body: list) -> bool:
        """True when no arena allocation made in one iteration of `body` can be reachable after it ends."""
        declared: set[str] = set()
        for n in _walk(body):
            if isinstance(n, LetStmt):
                declared.add(n.name)
            elif isinstance(n, ForStmt):
                declared.add(n.var_name)
        for n in _walk(body):
            if isinstance(n, AssignStmt):
                r = _root(n.target)
                if r not in declared:
                    t = self.ck.expr_types.get(id(n.value))
                    if t is None or t.kind not in SCALAR:
                        return False
            elif isinstance(n, CallExpr):
                if isinstance(n.callee, Ident):
                    if n.callee.name in self.fns and n.callee.name not in self.readonly_fns:
                        return False
                elif isinstance(n.callee, FieldExpr) and n.callee.field in LIST_MUTATORS:
                    if _root(n.callee.target) not in declared:
                        return False
        return True

    def alloc_free(self, body: list) -> bool:
        """True when one iteration of `body` cannot allocate arena memory, so a region mark would only cost time
        (native-2, D-057; B2's inner loop, B4's swap loop). Conservative: anything not listed allocates."""
        for n in _walk(body):
            if isinstance(n, ListLit):
                return False
            if isinstance(n, StrLit) and not all(isinstance(p, str) for p in n.parts):
                return False
            if isinstance(n, LetStmt) and self.decl_type(n).kind not in SCALAR:
                return False
            if isinstance(n, (AssignStmt, BinaryOp)):
                t = self.ck.expr_types.get(id(n.value if isinstance(n, AssignStmt) else n))
                if t is None or t.kind not in SCALAR:
                    return False
            if isinstance(n, ForStmt) and not isinstance(n.iterable, RangeExpr):
                return False
            if isinstance(n, CallExpr):
                c = n.callee
                if isinstance(c, Ident):
                    if c.name in self.fns:
                        if c.name not in self.scalar_fns:
                            return False
                    elif c.name not in ("abs", "min", "max", "print"):
                        return False
                elif isinstance(c, FieldExpr):
                    if not ((isinstance(c.target, Ident) and c.target.name == self.math_alias)
                            or c.field in ("length", "is_empty")):
                        return False
                else:
                    return False
        return True

    def find_scalar_fns(self) -> None:
        """Functions with only scalar parameters/result whose bodies cannot allocate (greatest fixed point)."""
        decls = {st.name: st for st in self.ck.program.stmts if isinstance(st, FnDecl)}
        cand = set()
        for name, st in decls.items():
            fi = self.fns[name]
            rt = fi.return_type
            if all(t is not None and t.kind in SCALAR for t in fi.param_types) and (
                    rt is None or rt.kind in SCALAR or rt.kind == "Void"):
                cand.add(name)
        self.scalar_fns = set(cand)
        changed = True
        while changed:
            changed = False
            for name in sorted(self.scalar_fns):
                try:
                    ok = self.alloc_free(decls[name].body)
                except NotNative:
                    ok = False
                if not ok:
                    self.scalar_fns.discard(name)
                    changed = True

    def block(self, stmts: list, ind: str) -> list[str]:
        out: list[str] = []
        for st in stmts:
            out.extend(self.stmt(st, ind))
        return out

    def stmt(self, st, ind: str) -> list[str]:
        I = ind
        if isinstance(st, (RecordDecl, FnDecl)):
            return []
        if isinstance(st, UsePythonStmt):
            if st.module != "math":
                raise NotNative(f'use python "{st.module}"')
            self.math_alias = st.alias
            return []
        if isinstance(st, LetStmt):
            t = self.decl_type(st)
            self.expect(st.value, t)
            pre, c = self.ex(st.value)
            c = self.copied(st.value, c)
            name = _id("v_", st.name)
            if not self.in_fn and ind == "  " and st.name in self.global_names:
                return [I + p for p in pre] + [f"{I}{name} = {c};"]
            if self.in_fn:
                self.fn_local_ok.add(st.name)
            return [I + p for p in pre] + [f"{I}{self.ctype(t)} {name} = {c};"]
        if isinstance(st, AssignStmt):
            self.expect(st.value, self.ck.stmt_types.get(id(st)) or self.ck.expr_types.get(id(st.target)))
            pre, c = self.ex(st.value)
            c = self.copied(st.value, c)
            if pre:
                t = self.tmp()
                pre = pre + [f"{self.ctype(self.ty(st.value))} {t} = {c};"]
                c = t
            tg = st.target
            if isinstance(tg, Ident):
                return [I + p for p in pre] + [f"{I}{_id('v_', tg.name)} = {c};"]
            if isinstance(tg, FieldExpr):
                tp, tc = self.ex(tg.target)
                return [I + p for p in pre + tp] + [f"{I}({tc})->{_id('v_', tg.field)} = {c};"]
            if isinstance(tg, IndexExpr):
                tt = self.ty(tg.target)
                if tt.kind != "List":
                    raise NotNative("index store")
                tp, (cl, ci) = self.seq([(*self.ex(tg.target), tg.target), (*self.ex(tg.index), tg.index)])
                return [I + p for p in pre + tp] + [
                    f"{I}xat({cl}, {ci}, {self.loc(tg)})->{self.slot_field(tt.elem)} = {self.unbox_store(tt.elem, c)};"]
            raise NotNative("assignment target")
        if isinstance(st, ExprStmt):
            e = st.expr
            if isinstance(e, CallExpr) and isinstance(e.callee, Ident) and e.callee.name == "print":
                return self.print_stmt(e, I)
            pre, c = self.ex(e)
            return [I + p for p in pre] + ([] if c == "/*void*/" else [f"{I}(void)({c});"])
        if isinstance(st, ReturnStmt):
            if st.value is None:
                return [f"{I}return;"]
            self.expect(st.value, self.cur_ret)
            pre, c = self.ex(st.value)
            v = st.value
            if not (isinstance(v, Ident) and v.name in self.fn_local_ok):
                c = self.copied(v, c)
            return [I + p for p in pre] + [f"{I}return {c};"]
        if isinstance(st, TrailingIfStmt):
            pre, c = self.ex(st.condition)
            return [I + p for p in pre] + [f"{I}if ({c}) {{"] + self.stmt(st.body, I + "  ") + [f"{I}}}"]
        if isinstance(st, IfStmt):
            return self.if_chain(st.branches, st.else_body, I)
        if isinstance(st, WhileStmt):
            pre, c = self.ex(st.condition)
            body = self.loop_body(st.body, I + "  ")
            if not pre:
                return [f"{I}while ({c}) {{"] + body + [f"{I}}}"]
            return [f"{I}for (;;) {{"] + [I + "  " + p for p in pre] + [f"{I}  if (!({c})) break;"] + body + [f"{I}}}"]
        if isinstance(st, ForStmt):
            v = _id("v_", st.var_name)
            if self.in_fn:
                self.fn_local_ok.add(st.var_name)
            it = st.iterable
            if isinstance(it, RangeExpr):
                pre, (a, b) = self.seq([(*self.ex(it.start), it.start), (*self.ex(it.end), it.end)])
                ta, tb = self.tmp(), self.tmp()
                out = [I + p for p in pre] + [f"{I}{{ int64_t {ta} = {a}, {tb} = {b};"]
                body = self.loop_body(st.body, I + "    ")
                if it.inclusive:
                    out += [f"{I}  if ({ta} <= {tb}) for (int64_t {v} = {ta};; {v}++) {{"] + body + \
                           [f"{I}    if ({v} == {tb}) break;", f"{I}  }}", f"{I}}}"]
                else:
                    out += [f"{I}  for (int64_t {v} = {ta}; {v} < {tb}; {v}++) {{"] + body + [f"{I}  }}", f"{I}}}"]
                return out
            tt = self.ty(it)
            if tt.kind != "List":
                raise NotNative(f"for over {tt.kind}")
            pre, c = self.ex(it)
            tl, ti = self.tmp(), self.tmp()
            elem_c = self.slot(tt.elem, f"{tl}->d[{ti}]")
            cp = self.copy_fn(tt.elem)
            if cp is not None:
                elem_c = f"{cp}({elem_c})"
            body = self.loop_body(st.body, I + "  ", [f"{I}  {self.ctype(tt.elem)} {v} = {elem_c};"])
            return [I + p for p in pre] + [f"{I}{{ XL *{tl} = {c};", f"{I}for (int64_t {ti} = 0; {ti} < {tl}->len; {ti}++) {{"
                                           ] + body + [f"{I}}} }}"]
        raise NotNative(type(st).__name__)

    def unbox_store(self, elem: Ty, c: str) -> str:
        if elem.kind in ("Int", "Bool", "Float"):
            return c
        return f"(void *)({c})"

    def loop_body(self, body: list, ind: str, prelude: list[str] | None = None) -> list[str]:
        lines = (prelude or []) + self.block(body, ind)
        if self.use_regions and not self.alloc_free(body) and self.region_safe(body) and any(
                isinstance(n, (ListLit, StrLit, CallExpr, LetStmt)) for n in _walk(body)):
            self.region_loops += 1
            m = self.tmp()
            return [f"{ind}XMark {m} = xmark();"] + lines + [f"{ind}xrelease({m});"]
        return lines

    def if_chain(self, branches, else_body, I: str) -> list[str]:
        br = branches[0]
        pre, c = self.ex(br.condition)
        out = [I + p for p in pre] + [f"{I}if ({c}) {{"] + self.block(br.body, I + "  ") + [f"{I}}}"]
        rest = branches[1:]
        if rest:
            out[-1] = f"{I}}} else {{"
            out += self.if_chain(rest, else_body, I + "  ") + [f"{I}}}"]
        elif else_body:
            out[-1] = f"{I}}} else {{"
            out += self.block(else_body, I + "  ") + [f"{I}}}"]
        return out

    def print_stmt(self, e: CallExpr, I: str) -> list[str]:
        if len(e.args) == 1 and isinstance(e.args[0].value, StrLit):
            pre, lines = self.build_text(e.args[0].value.parts)
        else:
            parts: list = []
            for i, a in enumerate(e.args):
                if i:
                    parts.append(" ")
                parts.append(a.value)
            pre, lines = self.build_text(parts)
        return [I + p for p in pre + lines] + [f"{I}xprint_line();"]

    # ---------- program ----------
    def program(self, use_regions: bool = True) -> str:
        self.use_regions = use_regions
        self.in_fn = False
        self.cur_ret = None
        prog = self.ck.program
        for st in prog.stmts:
            if isinstance(st, UsePythonStmt):
                if st.module != "math":
                    raise NotNative(f'use python "{st.module}"')
                self.math_alias = st.alias
        if self.math_alias:
            self.fix_any_types()
        self.find_scalar_fns()
        self.find_frozen_records()
        # records
        rec_lines: list[str] = []
        for name, rec in self.records.items():
            rn = _id("R_", name)
            rec_lines.append(f"typedef struct {rn} {rn};")
        for name, rec in self.records.items():
            rn = _id("R_", name)
            fields = " ".join(f"{self.ctype(rec.fields[f])} {_id('v_', f)};" for f in rec.field_order)
            rec_lines.append(f"struct {rn} {{ {fields or 'char unused;'} }};")
        # globals
        for st in prog.stmts:
            if isinstance(st, LetStmt):
                self.global_names.add(st.name)
                self.globals_decl.append(f"static {self.ctype(self.decl_type(st))} {_id('v_', st.name)};")
        # functions
        fn_src: list[str] = []
        for st in prog.stmts:
            if isinstance(st, FnDecl):
                fi = self.fns[st.name]
                if any(p is None for p in fi.param_types):
                    raise NotNative("function with untyped parameters")
                rt = fi.return_type
                rc = "void" if rt is None or rt.kind == "Void" else self.ctype(rt)
                params = ", ".join(f"{self.ctype(t)} {_id('v_', p.name)}" for p, t in zip(st.params, fi.param_types)) \
                    or "void"
                sig = f"static {rc} {_id('f_', st.name)}({params})"
                self.protos.append(sig + ";")
                self.in_fn = True
                self.cur_ret = rt if rt is not None and rt.kind != "Void" else None
                self.fn_local_ok = set()
                body = self.block(st.body, "  ")
                self.in_fn = False
                fn_src.append(sig + " {\n" + "\n".join(body) + "\n}")
        main_body = self.block(prog.stmts, "  ")
        locs = ",\n".join("  " + c_str(x) for x in (self.locs or ["?"]))
        return "\n".join([
            "/* Generated by the Excession compiler (native-1, D-055). Do not edit. */",
            RUNTIME_C,
            *rec_lines,
            *self.globals_decl,
            *self.consts,
            *self.protos,
            *self.helpers,
            *fn_src,
            f"static const char *const XLOC[] = {{\n{locs}\n}};",
            "int main(void) {",
            "  static char obuf[1 << 16]; setvbuf(stdout, obuf, _IOFBF, sizeof obuf);",
            "  XLOCP = XLOC;",
            *main_body,
            "  fflush(stdout);",
            "  return 0;",
            "}",
            "",
        ])


def generate_c(checked: CheckResult, file: str, *, use_regions: bool = True) -> str:
    """C source for the whole program, or NotNative(reason)."""
    g = CGen(checked, file)
    return g.program(use_regions=use_regions)

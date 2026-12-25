# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# B2 spectral-norm CPython reference: same algorithm, same loop shape as b2_spectral.exc.
def eval_a(fi, fj):
    s = fi + fj
    return 1.0 / (s * (s + 1.0) / 2.0 + fi + 1.0)

def mul_av(v, n):
    out = []
    i = 0; fi = 0.0
    while i < n:
        acc = 0.0; j = 0; fj = 0.0
        while j < n:
            acc = acc + eval_a(fi, fj) * v[j]
            j += 1; fj += 1.0
        out.append(acc); i += 1; fi += 1.0
    return out

def mul_atv(v, n):
    out = []
    i = 0; fi = 0.0
    while i < n:
        acc = 0.0; j = 0; fj = 0.0
        while j < n:
            acc = acc + eval_a(fj, fi) * v[j]
            j += 1; fj += 1.0
        out.append(acc); i += 1; fi += 1.0
    return out

n = 100
u = [1.0] * n
v = []
for _ in range(10):
    v = mul_atv(mul_av(u, n), n)
    u = mul_atv(mul_av(v, n), n)
vbv = 0.0; vv = 0.0
for m in range(n):
    vbv = vbv + u[m] * v[m]; vv = vv + v[m] * v[m]
print(vbv / vv)

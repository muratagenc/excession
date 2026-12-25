/* Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
   B2 spectral-norm hand ablation for native-3b (D-062): ROW-BLOCKED exact vectorization.
   Same algorithm and per-row float operation order as bench/c/b2_spectral.c: each out[i] is still
   acc = ((0 + a(i,0)v0) + a(i,1)v1) + ... in j order; we only compute 4 rows i..i+3 side by side
   (one SIMD lane per row), so every lane does exactly the scalar ops of its row -> bit-identical.
   No reassociation, no fast-math, -ffp-contract=off (no FMA).
   Control row `c_O2_handrows` in tools/bench_vs_c.py: built -O2 -ffp-contract=off with the same x86-64-v3 clone
   Excession uses (a "hand-optimized C" row, never the claim baseline: D-062 section 3).
   Build:  gcc -std=gnu11 -O2 -ffp-contract=off [-DATTR='...'] bench/c/b2_spectral_rows.c -o b2rows
   Run:    ./b2rows 2000   (must print the same %.17g line as bench/c/b2_spectral.c built at -O2) */
#include <stdio.h>
#include <stdlib.h>
#ifndef ATTR
#define ATTR
#endif
#ifndef W
#define W 4 /* rows per block: 4 for AVX2 clones, 2 for the SSE2 baseline */
#endif
typedef double v4 __attribute__((vector_size(8 * W)));

static double eval_a(double fi, double fj) { double s = fi + fj; return 1.0 / (s * (s + 1.0) / 2.0 + fi + 1.0); }

/* ta = 0: out[i] = sum_j A(i,j) v[j];  ta = 1: out[i] = sum_j A(j,i) v[j] */
ATTR static void mul(const double *v, double *out, int n, int ta) {
    const v4 one = (v4){0} + 1.0, two = (v4){0} + 2.0;
    int i = 0;
    for (; i + W <= n; i += W) {
        v4 fi, acc = (v4){0};
        for (int k = 0; k < W; k++) fi[k] = (double)(i + k);
        double fj = 0.0;
        for (int j = 0; j < n; j++, fj += 1.0) {
            v4 vfj = (v4){0} + fj, vj = (v4){0} + v[j];
            /* eval_a(fi, fj) or eval_a(fj, fi): s = a + b, then s*(s+1)/2 + first + 1 */
            v4 s = ta ? vfj + fi : fi + vfj;
            v4 first = ta ? vfj : fi;
            v4 a = one / (s * (s + one) / two + first + one);
            acc = acc + a * vj;
        }
        for (int k = 0; k < W; k++) out[i + k] = acc[k];
    }
    for (; i < n; i++) {
        double acc = 0.0, fj = 0.0, fi = (double)i;
        for (int j = 0; j < n; j++, fj += 1.0) acc = acc + (ta ? eval_a(fj, fi) : eval_a(fi, fj)) * v[j];
        out[i] = acc;
    }
}

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 100;
    double *u = malloc(sizeof(double) * n), *v = malloc(sizeof(double) * n), *t = malloc(sizeof(double) * n);
    for (int i = 0; i < n; i++) u[i] = 1.0;
    for (int it = 0; it < 10; it++) { mul(u, t, n, 0); mul(t, v, n, 1); mul(v, t, n, 0); mul(t, u, n, 1); }
    double vbv = 0.0, vv = 0.0;
    for (int m = 0; m < n; m++) { vbv = vbv + u[m] * v[m]; vv = vv + v[m] * v[m]; }
    printf("%.17g\n", vbv / vv);
    free(u); free(v); free(t);
    return 0;
}

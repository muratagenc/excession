/* Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
   B2 spectral-norm, plain idiomatic C reference (native-1, D-055): same algorithm as bench/b2_spectral.exc.
   Usage: b2_spectral [n]  (default 100). Written for this project, not copied. */
#include <stdio.h>
#include <stdlib.h>
/* native-3b control (D-062, haiku): -DRESTRICT adds C99 `restrict` to the list pointers, to test whether "no aliasing"
   alone lets gcc reach Excession's speed. The default build is unchanged. */
#ifdef RESTRICT
#define XR restrict
#else
#define XR
#endif

static double eval_a(double fi, double fj) { double s = fi + fj; return 1.0 / (s * (s + 1.0) / 2.0 + fi + 1.0); }

static void mul_av(const double *XR v, double *XR out, int n) {
    double fi = 0.0;
    for (int i = 0; i < n; i++, fi += 1.0) {
        double acc = 0.0, fj = 0.0;
        for (int j = 0; j < n; j++, fj += 1.0) acc = acc + eval_a(fi, fj) * v[j];
        out[i] = acc;
    }
}
static void mul_atv(const double *XR v, double *XR out, int n) {
    double fi = 0.0;
    for (int i = 0; i < n; i++, fi += 1.0) {
        double acc = 0.0, fj = 0.0;
        for (int j = 0; j < n; j++, fj += 1.0) acc = acc + eval_a(fj, fi) * v[j];
        out[i] = acc;
    }
}

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 100;
    double *u = malloc(sizeof(double) * n), *v = malloc(sizeof(double) * n), *t = malloc(sizeof(double) * n);
    for (int i = 0; i < n; i++) u[i] = 1.0;
    for (int it = 0; it < 10; it++) { mul_av(u, t, n); mul_atv(t, v, n); mul_av(v, t, n); mul_atv(t, u, n); }
    double vbv = 0.0, vv = 0.0;
    for (int m = 0; m < n; m++) { vbv = vbv + u[m] * v[m]; vv = vv + v[m] * v[m]; }
    printf("%.17g\n", vbv / vv);
    free(u); free(v); free(t);
    return 0;
}

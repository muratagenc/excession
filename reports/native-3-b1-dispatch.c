/* Copyright 2026 Murat A. Genc. Apache-2.0.
   B1 n-body hand test for native-3 (D-060): pair-split + runtime CPU dispatch in a DEFAULT -O2 binary.
   Derived from reports/native-2b-b1-soa.c; same algorithm and float operation order as bench/c/b1_nbody.c.
   Dispatched build (the D-060 form):
     gcc -std=c11 -ffp-contract=off -O2 -DPAIRS \
       '-DATTR=__attribute__((target_clones("arch=x86-64-v3","default"),optimize("O3")))' \
       reports/native-3-b1-dispatch.c -lm && ./a.out 5000000
   Without -DATTR the pair pass is the portable baseline (the fallback); both must print identical bits. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#define NB 5
#define NP 10
static double x[NB], y[NB], z[NB], vx[NB], vy[NB], vz[NB], m[NB];
static double energy(void) {
    double e = 0.0;
    for (int i = 0; i < NB; i++) {
        e = e + 0.5 * m[i] * (vx[i] * vx[i] + vy[i] * vy[i] + vz[i] * vz[i]);
        for (int j = i + 1; j < NB; j++) {
            double dx = x[i] - x[j], dy = y[i] - y[j], dz = z[i] - z[j];
            e = e - m[i] * m[j] / sqrt(dx * dx + dy * dy + dz * dz);
        }
    }
    return e;
}
static const int pi_[NP] = {0,0,0,0,1,1,1,2,2,3}, pj_[NP] = {1,2,3,4,2,3,4,3,4,4};
#ifndef ATTR
#define ATTR
#endif
ATTR static void pairs_step(void) {
    const double dt = 0.01;
    double DX[NP], DY[NP], DZ[NP], MAG[NP];
        for (int k = 0; k < NP; k++) { DX[k] = x[pi_[k]] - x[pj_[k]]; DY[k] = y[pi_[k]] - y[pj_[k]]; DZ[k] = z[pi_[k]] - z[pj_[k]]; }
        for (int k = 0; k < NP; k++) { double d2 = DX[k] * DX[k] + DY[k] * DY[k] + DZ[k] * DZ[k]; MAG[k] = dt / (d2 * sqrt(d2)); }
        for (int k = 0; k < NP; k++) { int i = pi_[k], j = pj_[k]; double mi = m[i] * MAG[k], mj = m[j] * MAG[k];
            vx[i] = vx[i] - DX[k] * mj; vy[i] = vy[i] - DY[k] * mj; vz[i] = vz[i] - DZ[k] * mj;
            vx[j] = vx[j] + DX[k] * mi; vy[j] = vy[j] + DY[k] * mi; vz[j] = vz[j] + DZ[k] * mi; }
}
int main(int argc, char **argv) {
    long steps = argc > 1 ? atol(argv[1]) : 20000;
    const double pi = 3.141592653589793, sm = 4.0 * pi * pi, dpy = 365.24;
    double init[NB][7] = {
        {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, sm},
        {4.84143144246472090, -1.16032004402742839, -0.103622044471123109, 0.00166007664274403694 * dpy,
         0.00769901118419740425 * dpy, -0.0000690460016972063023 * dpy, 0.000954791938424326609 * sm},
        {8.34336671824457987, 4.12479856412430479, -0.403523417114321381, -0.00276742510726862411 * dpy,
         0.00499852801234917238 * dpy, 0.0000230417297573763929 * dpy, 0.000285885980666130812 * sm},
        {12.8943695621391310, -15.1111514016986312, -0.223307578892655734, 0.00296460137564761618 * dpy,
         0.00237847173959480950 * dpy, -0.0000296589568540237556 * dpy, 0.0000436624404335156298 * sm},
        {15.3796971148509165, -25.9193146099879641, 0.179258772950371181, 0.00268067772490389322 * dpy,
         0.00162824170038242295 * dpy, -0.0000951592254519715870 * dpy, 0.0000515138902046611451 * sm}};
    for (int i = 0; i < NB; i++) { x[i] = init[i][0]; y[i] = init[i][1]; z[i] = init[i][2];
        vx[i] = init[i][3]; vy[i] = init[i][4]; vz[i] = init[i][5]; m[i] = init[i][6]; }
    double px = 0.0, py = 0.0, pz = 0.0;
    for (int i = 0; i < NB; i++) { px = px + vx[i] * m[i]; py = py + vy[i] * m[i]; pz = pz + vz[i] * m[i]; }
    vx[0] = 0.0 - px / sm; vy[0] = 0.0 - py / sm; vz[0] = 0.0 - pz / sm;
    printf("%.17g\n", energy());
    const double dt = 0.01;
    for (long s = 0; s < steps; s++) {
#ifdef PAIRS
        pairs_step();
#else
        for (int i = 0; i < NB; i++)
            for (int j = i + 1; j < NB; j++) {
                double dx = x[i] - x[j], dy = y[i] - y[j], dz = z[i] - z[j];
                double d2 = dx * dx + dy * dy + dz * dz;
                double mag = dt / (d2 * sqrt(d2));
                double mi = m[i] * mag, mj = m[j] * mag;
                vx[i] = vx[i] - dx * mj; vy[i] = vy[i] - dy * mj; vz[i] = vz[i] - dz * mj;
                vx[j] = vx[j] + dx * mi; vy[j] = vy[j] + dy * mi; vz[j] = vz[j] + dz * mi;
            }
#endif
        for (int k = 0; k < NB; k++) { x[k] = x[k] + dt * vx[k]; y[k] = y[k] + dt * vy[k]; z[k] = z[k] + dt * vz[k]; }
    }
    printf("%.17g\n", energy());
    return 0;
}

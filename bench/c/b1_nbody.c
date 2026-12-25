/* Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
   B1 n-body, plain idiomatic C reference (native-1, D-055): same algorithm and operation order as
   bench/b1_nbody.exc. Usage: b1_nbody [steps]  (default 20000). Written for this project, not copied. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct { double x, y, z, vx, vy, vz, mass; } Body;
#define NB 5

static double energy(const Body *b, int n) {
    double e = 0.0;
    for (int i = 0; i < n; i++) {
        e = e + 0.5 * b[i].mass * (b[i].vx * b[i].vx + b[i].vy * b[i].vy + b[i].vz * b[i].vz);
        for (int j = i + 1; j < n; j++) {
            double dx = b[i].x - b[j].x, dy = b[i].y - b[j].y, dz = b[i].z - b[j].z;
            double d = sqrt(dx * dx + dy * dy + dz * dz);
            e = e - b[i].mass * b[j].mass / d;
        }
    }
    return e;
}

int main(int argc, char **argv) {
    long steps = argc > 1 ? atol(argv[1]) : 20000;
    const double pi = 3.141592653589793, sm = 4.0 * pi * pi, dpy = 365.24;
    Body b[NB] = {
        {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, sm},
        {4.84143144246472090, -1.16032004402742839, -0.103622044471123109, 0.00166007664274403694 * dpy,
         0.00769901118419740425 * dpy, -0.0000690460016972063023 * dpy, 0.000954791938424326609 * sm},
        {8.34336671824457987, 4.12479856412430479, -0.403523417114321381, -0.00276742510726862411 * dpy,
         0.00499852801234917238 * dpy, 0.0000230417297573763929 * dpy, 0.000285885980666130812 * sm},
        {12.8943695621391310, -15.1111514016986312, -0.223307578892655734, 0.00296460137564761618 * dpy,
         0.00237847173959480950 * dpy, -0.0000296589568540237556 * dpy, 0.0000436624404335156298 * sm},
        {15.3796971148509165, -25.9193146099879641, 0.179258772950371181, 0.00268067772490389322 * dpy,
         0.00162824170038242295 * dpy, -0.0000951592254519715870 * dpy, 0.0000515138902046611451 * sm}};
    double px = 0.0, py = 0.0, pz = 0.0;
    for (int i = 0; i < NB; i++) { px = px + b[i].vx * b[i].mass; py = py + b[i].vy * b[i].mass; pz = pz + b[i].vz * b[i].mass; }
    b[0].vx = 0.0 - px / sm; b[0].vy = 0.0 - py / sm; b[0].vz = 0.0 - pz / sm;
    printf("%.17g\n", energy(b, NB));
    const double dt = 0.01;
    for (long s = 0; s < steps; s++) {
        for (int i = 0; i < NB; i++)
            for (int j = i + 1; j < NB; j++) {
                double dx = b[i].x - b[j].x, dy = b[i].y - b[j].y, dz = b[i].z - b[j].z;
                double d2 = dx * dx + dy * dy + dz * dz;
                double dist = sqrt(d2);
                double mag = dt / (d2 * dist);
                double mi = b[i].mass * mag, mj = b[j].mass * mag;
                b[i].vx = b[i].vx - dx * mj; b[i].vy = b[i].vy - dy * mj; b[i].vz = b[i].vz - dz * mj;
                b[j].vx = b[j].vx + dx * mi; b[j].vy = b[j].vy + dy * mi; b[j].vz = b[j].vz + dz * mi;
            }
        for (int k = 0; k < NB; k++) { b[k].x = b[k].x + dt * b[k].vx; b[k].y = b[k].y + dt * b[k].vy; b[k].z = b[k].z + dt * b[k].vz; }
    }
    printf("%.17g\n", energy(b, NB));
    return 0;
}

# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# B1 n-body CPython reference: same algorithm and float operation order as b1_nbody.exc.
import math


class Body:
    def __init__(self, x, y, z, vx, vy, vz, mass):
        self.x, self.y, self.z, self.vx, self.vy, self.vz, self.mass = x, y, z, vx, vy, vz, mass


pi = 3.141592653589793
solar_mass = 4.0 * pi * pi
dpy = 365.24


def energy(bodies):
    e = 0.0
    n = len(bodies)
    for i in range(n):
        b = bodies[i]
        e = e + 0.5 * b.mass * (b.vx * b.vx + b.vy * b.vy + b.vz * b.vz)
        for j in range(i + 1, n):
            dx = b.x - bodies[j].x
            dy = b.y - bodies[j].y
            dz = b.z - bodies[j].z
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            e = e - b.mass * bodies[j].mass / d
    return e


bodies = [
    Body(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, solar_mass),
    Body(4.84143144246472090e+00, -1.16032004402742839e+00, -1.03622044471123109e-01, 1.66007664274403694e-03 * dpy, 7.69901118419740425e-03 * dpy, -6.90460016972063023e-05 * dpy, 9.54791938424326609e-04 * solar_mass),
    Body(8.34336671824457987e+00, 4.12479856412430479e+00, -4.03523417114321381e-01, -2.76742510726862411e-03 * dpy, 4.99852801234917238e-03 * dpy, 2.30417297573763929e-05 * dpy, 2.85885980666130812e-04 * solar_mass),
    Body(1.28943695621391310e+01, -1.51111514016986312e+01, -2.23307578892655734e-01, 2.96460137564761618e-03 * dpy, 2.37847173959480950e-03 * dpy, -2.96589568540237556e-05 * dpy, 4.36624404335156298e-05 * solar_mass),
    Body(1.53796971148509165e+01, -2.59193146099879641e+01, 1.79258772950371181e-01, 2.68067772490389322e-03 * dpy, 1.62824170038242295e-03 * dpy, -9.51592254519715870e-05 * dpy, 5.15138902046611451e-05 * solar_mass),
]

px = py = pz = 0.0
for b in bodies:
    px = px + b.vx * b.mass
    py = py + b.vy * b.mass
    pz = pz + b.vz * b.mass
bodies[0].vx = 0.0 - px / solar_mass
bodies[0].vy = 0.0 - py / solar_mass
bodies[0].vz = 0.0 - pz / solar_mass

print(energy(bodies))
dt = 0.01
n = len(bodies)
for step in range(20000):
    for i in range(n):
        for j in range(i + 1, n):
            dx = bodies[i].x - bodies[j].x
            dy = bodies[i].y - bodies[j].y
            dz = bodies[i].z - bodies[j].z
            d2 = dx * dx + dy * dy + dz * dz
            dist = math.sqrt(d2)
            mag = dt / (d2 * dist)
            mi = bodies[i].mass * mag
            mj = bodies[j].mass * mag
            bodies[i].vx = bodies[i].vx - dx * mj
            bodies[i].vy = bodies[i].vy - dy * mj
            bodies[i].vz = bodies[i].vz - dz * mj
            bodies[j].vx = bodies[j].vx + dx * mi
            bodies[j].vy = bodies[j].vy + dy * mi
            bodies[j].vz = bodies[j].vz + dz * mi
    for k in range(n):
        bodies[k].x = bodies[k].x + dt * bodies[k].vx
        bodies[k].y = bodies[k].y + dt * bodies[k].vy
        bodies[k].z = bodies[k].z + dt * bodies[k].vz
print(energy(bodies))

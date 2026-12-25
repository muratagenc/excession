# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# B4 fannkuch-redux CPython reference: same algorithm as b4_fannkuch.exc, n = 9.
n = 9
perm1 = list(range(n))
count = [0] * n
max_flips = 0
checksum = 0
perm_count = 0
r = n
while True:
    while r != 1:
        count[r - 1] = r
        r -= 1
    perm = perm1[:]
    flips = 0
    k = perm[0]
    while k != 0:
        lo, hi = 0, k
        while lo < hi:
            perm[lo], perm[hi] = perm[hi], perm[lo]
            lo += 1
            hi -= 1
        flips += 1
        k = perm[0]
    if flips > max_flips:
        max_flips = flips
    checksum += flips if perm_count % 2 == 0 else -flips
    done = False
    while True:
        if r == n:
            done = True
            break
        p0 = perm1[0]
        for j in range(r):
            perm1[j] = perm1[j + 1]
        perm1[r] = p0
        count[r] -= 1
        if count[r] > 0:
            break
        r += 1
    if done:
        break
    perm_count += 1
print(checksum)
print(f"Pfannkuchen({n}) = {max_flips}")

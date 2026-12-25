/* Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
   B4 fannkuch-redux, plain idiomatic C reference (native-1, D-055): same algorithm and permutation order as
   bench/b4_fannkuch.exc. Usage: b4_fannkuch [n]  (default 9). Written for this project, not copied.
   Elements are int64_t like Excession's Int (native-1 close-out, reports/native-1-b4.md): with 32-bit `int`
   elements this program was ~3% slower and gave Excession a B4 "win" that was only a data-width difference.
   -DINT32 builds the old 32-bit version as a labelled control row. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef INT32
typedef int elem;
#else
typedef int64_t elem;
#endif

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 9;
    elem perm1[32], count[32], perm[32];
    for (int i = 0; i < n; i++) { perm1[i] = i; count[i] = 0; }
    long max_flips = 0, checksum = 0, perm_count = 0;
    int r = n;
    for (;;) {
        while (r != 1) { count[r - 1] = r; r--; }
        memcpy(perm, perm1, sizeof(elem) * n);
        long flips = 0;
        elem k = perm[0];
        while (k != 0) {
            elem lo = 0, hi = k;
            while (lo < hi) { elem t = perm[lo]; perm[lo] = perm[hi]; perm[hi] = t; lo++; hi--; }
            flips++;
            k = perm[0];
        }
        if (flips > max_flips) max_flips = flips;
        checksum += (perm_count % 2 == 0) ? flips : -flips;
        for (;;) {
            if (r == n) goto done;
            elem p0 = perm1[0];
            for (int j = 0; j < r; j++) perm1[j] = perm1[j + 1];
            perm1[r] = p0;
            if (--count[r] > 0) break;
            r++;
        }
        perm_count++;
    }
done:
    printf("%ld\nPfannkuchen(%d) = %ld\n", checksum, n, max_flips);
    return 0;
}

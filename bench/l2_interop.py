# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# L2 interop CPython reference: same loop as l2_interop.exc.
import math

total = 0.0
x = 0.0
i = 0
while i < 200000:
    r = math.sqrt(x)
    total = total + r
    x = x + 1.0
    i = i + 1
print(total)

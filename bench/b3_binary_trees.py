# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
# B3 binary-trees CPython reference: same algorithm as b3_binary_trees.exc (node = object with a kids list).


class Node:
    def __init__(self, kids):
        self.kids = kids


def make(d):
    if d == 0:
        return Node([])
    return Node([make(d - 1), make(d - 1)])


def check(n):
    if len(n.kids) == 0:
        return 1
    return 1 + check(n.kids[0]) + check(n.kids[1])


min_depth = 4
max_depth = 12
stretch = max_depth + 1
print(f"stretch tree of depth {stretch} check: {check(make(stretch))}")
long_lived = make(max_depth)
for d in range(min_depth, max_depth + 1, 2):
    iters = 2 ** (max_depth - d + min_depth)
    total = 0
    for _ in range(iters):
        total = total + check(make(d))
    print(f"{iters} trees of depth {d} check: {total}")
print(f"long lived tree of depth {max_depth} check: {check(long_lived)}")

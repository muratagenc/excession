/* Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
   B3 binary-trees, plain idiomatic C reference (native-1, D-055): same algorithm as bench/b3_binary_trees.exc,
   malloc/free per node. Compile with -DPOOL for the pool-allocator control (a bump pool reset per tree, the
   technique the fastest Benchmarks Game C entries use via APR pools). Usage: b3_binary_trees [max_depth]. */
#include <stdio.h>
#include <stdlib.h>

typedef struct Node { struct Node *l, *r; } Node;

#ifdef POOL
static char *pool; static size_t pool_off, pool_cap;
static Node *alloc_node(void) {
    if (pool_off + sizeof(Node) > pool_cap) { fputs("pool full\n", stderr); exit(1); }
    Node *n = (Node *)(pool + pool_off); pool_off += sizeof(Node); return n; }
#define FREE_TREE(t) ((void)0)
#else
static Node *alloc_node(void) { return (Node *)malloc(sizeof(Node)); }
static void free_tree(Node *t) { if (t->l) { free_tree(t->l); free_tree(t->r); } free(t); }
#define FREE_TREE(t) free_tree(t)
#endif

static Node *make(int d) {
    Node *n = alloc_node();
    if (d == 0) { n->l = n->r = NULL; return n; }
    n->l = make(d - 1); n->r = make(d - 1); return n;
}
static long check(const Node *n) { return n->l ? 1 + check(n->l) + check(n->r) : 1; }

int main(int argc, char **argv) {
    int min_depth = 4, max_depth = argc > 1 ? atoi(argv[1]) : 12, stretch = max_depth + 1;
#ifdef POOL
    pool_cap = sizeof(Node) * (((size_t)1 << (stretch + 2)) + 16); pool = malloc(pool_cap);
    size_t base;
#endif
    { Node *s = make(stretch); printf("stretch tree of depth %d check: %ld\n", stretch, check(s)); FREE_TREE(s);
#ifdef POOL
      pool_off = 0;
#endif
    }
    Node *long_lived = make(max_depth);
#ifdef POOL
    base = pool_off;
#endif
    for (int d = min_depth; d <= max_depth; d += 2) {
        long iters = 1;
        for (int k = 0; k < max_depth - d + min_depth; k++) iters *= 2;
        long total = 0;
        for (long i = 0; i < iters; i++) {
            Node *t = make(d); total += check(t); FREE_TREE(t);
#ifdef POOL
            pool_off = base;
#endif
        }
        printf("%ld trees of depth %d check: %ld\n", iters, d, total);
    }
    printf("long lived tree of depth %d check: %ld\n", max_depth, check(long_lived));
    return 0;
}

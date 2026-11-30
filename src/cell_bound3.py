#!/usr/bin/env python3
"""Model v3 = model v2 (cell_bound2.py) + exact half counts + translation lex-leader symmetry breaking.

Notation: A = {v : bit 0 of v is 0}, B = {v : bit 0 is 1} (the two halves along coordinate 0, the least-used direction
after v2's sorting); vA, vB = chosen vertices in A, B; eA, eB = pit edges inside A, B; c0 = pit edges between A and B.
Exact unary counters are added for vA, vB, eB (v2 already has eA and c0), so a sub-case can fix all five counts
(cube3.py). Facts that make the split complete, for a snakepit F with k components (proved in the README):
  E = eA + eB + c0;  kA = vA - eA and kB = vB - eB are the component counts of F[A], F[B];  k = kA + kB - c0 (each
  cross edge joins two different components); c0 <= 2 kA and c0 <= 2 kB (the A-end of a cross edge has at most one
  neighbour inside A, so it is an end or an isolated vertex of F[A]; distinct cross edges have distinct ends);
  eA <= L(n-1, kA), eB <= L(n-1, kB).
Translation lex-leader: v2 fixed vertex 0 to be an end (in F, at most one chosen neighbour) after sorting the
direction counts. Translating by any other end u keeps both properties, so among those translates we may take the
lexicographically largest x-vector (x_0 first): for every u, if u is an end of F then x >=_lex (x translated by u).
"""
import argparse
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import cell_bound2  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def lex_geq_if(pool, cls, a, b, cond, tag):
    """cond -> a >=_lex b (index 0 most significant); chain encoding with equality prefix variables."""
    prev = None
    for i, (ai, bi) in enumerate(zip(a, b)):
        if ai == bi:
            continue
        pre = [-cond] + ([] if prev is None else [-prev])
        cls.append(pre + [ai, -bi])                       # equal so far -> a_i >= b_i
        e = pool.id(("lexeq", tag, i))
        cls.append(pre + [ai, bi, e])                     # equal so far and a_i == b_i -> still equal
        cls.append(pre + [-ai, -bi, e])
        prev = e


def build(n, k, E, lex=True):
    m = cell_bound2.build(n, k, E)
    pool, cls, x, y = m["pool"], m["cls"], m["x"], m["y"]
    N = 1 << n
    A = [u for u in range(N) if u & 1 == 0]
    B = [u for u in range(N) if u & 1 == 1]
    eB_lits = [y[(u, u ^ (1 << j))] for u in B for j in range(1, n) if (u >> j) & 1 == 0]
    m["vA"] = cell_bound2.unary(pool, cls, [x[u] for u in A])
    m["vB"] = cell_bound2.unary(pool, cls, [x[u] for u in B])
    m["eB"] = cell_bound2.unary(pool, cls, eB_lits)
    if lex:
        nb = lambda u: [x[u ^ (1 << j)] for j in range(n)]
        for u in range(1, N):
            # z <- x_u and (at most one chosen neighbour): z or not x_u or (some two neighbours chosen)
            z = pool.id(("isend", u))
            cnt = cell_bound2.unary(pool, cls, nb(u))         # cnt[1] <-> at least two chosen neighbours
            cls.append([z, -x[u], cnt[1]])
            lex_geq_if(pool, cls, [x[v] for v in range(N)], [x[v ^ u] for v in range(N)], z, u)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--nolex", action="store_true")
    ap.add_argument("--solver", default="cadical153")
    a = ap.parse_args()
    t0 = time.time()
    m = build(a.n, a.k, a.E, not a.nolex)
    tb = time.time() - t0
    with Solver(name=a.solver, bootstrap_with=m["cls"]) as s:
        ok = s.solve()
        chosen = [u for u in range(1 << a.n) if s.get_model()[m["x"][u] - 1] > 0] if ok else None
    print("v3 n=%d k=%d E>=%d lex=%s: %s in %.1fs (build %.1fs, %d clauses)" %
          (a.n, a.k, a.E, not a.nolex, "SAT" if ok else "UNSAT", time.time() - t0, tb, len(m["cls"])), flush=True)
    if chosen:
        print("witness:", chosen)


if __name__ == "__main__":
    main()

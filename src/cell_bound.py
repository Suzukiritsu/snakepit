#!/usr/bin/env python3
"""SAT test of "is there a snakepit in Q_n with exactly k components and at least E edges?".

UNSAT proves L(n,k) <= E-1. Used on cells where the search value is close to the forest bound, to try to close them.

Encoding (CaDiCaL via PySAT), vertex v of Q_n = integer, bit j = coordinate j:
  x_v vertex chosen; y_uv <-> x_u & x_v for every cube edge
  max degree 2: for every v and every 3 neighbours a,b,c: not(x_v & x_a & x_b & x_c)
  every square has <= 3 chosen vertices; no induced 6-cycle in any 3-subcube
  exact acyclicity (level encoding): every chosen vertex is an end (<= 1 chosen neighbour) or has a support pointer to a
    chosen neighbour of strictly smaller level (order encoding g[v][l] = [level(v) >= l], levels 1..Lmax). A cycle has no
    ends, so following the pointers around it the level would decrease forever. Every path is labelled by the distance to
    its nearer end, and such a label is at most floor((len-1)/2) for a path of len vertices, so Lmax = 2^(n-2) suffices.
  sum x <= 2^(n-1) (forest bound, n >= 4); sum y >= E; sum x + sum (not y) = k + |edges|  (i.e. V - E = k)
Symmetry breaking (valid when E >= 1, so the pit has a path with at least one edge): translate so that one end of
such a path is vertex 0 and permute coordinates so that its neighbour is vertex 1: x_0 = x_1 = 1, x_{2^j} = 0 for j >= 1.
Optional lex-leader constraints for the transpositions (j j+1), j >= 1, which fix vertices 0 and 1.
"""
import argparse
import itertools
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


def lex_geq(pool, a, b, tag):
    """Clauses for a >=_lex b (index 0 most significant)."""
    cls, prev = [], None
    for i, (ai, bi) in enumerate(zip(a, b)):
        if ai == bi:
            continue
        cond = [] if prev is None else [-prev]
        cls.append(cond + [ai, -bi])          # equal so far -> a_i >= b_i
        e = pool.id(("eq", tag, i))
        if prev is not None:
            cls.append([-e, prev])
        cls.append([-e, -ai, bi])
        cls.append([-e, ai, -bi])
        cls.append(cond + [ai, bi, e])
        cls.append(cond + [-ai, -bi, e])
        prev = e
    return cls


def build(n, k, E, lex=True):
    N, H = 1 << n, 1 << (n - 1)
    pool = IDPool()
    x = [pool.id(("x", u)) for u in range(N)]
    cls, ys = [], []
    for u in range(N):
        for j in range(n):
            w = u ^ (1 << j)
            if u < w:
                e = pool.id(("y", u, w))
                ys.append(e)
                cls += [[-e, x[u]], [-e, x[w]], [e, -x[u], -x[w]]]
    for u in range(N):
        nb = [x[u ^ (1 << j)] for j in range(n)]
        for a, b, c in itertools.combinations(nb, 3):
            cls.append([-x[u], -a, -b, -c])
        for i, j in itertools.combinations(range(n), 2):
            if not (u >> i) & 1 and not (u >> j) & 1:
                cls.append([-x[u], -x[u | 1 << i], -x[u | 1 << j], -x[u | 1 << i | 1 << j]])
        for i, j, l in itertools.combinations(range(n), 3):
            if (u >> i) & 1 or (u >> j) & 1 or (u >> l) & 1:
                continue
            cube = [u | (a << i) | (b << j) | (c << l) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
            for p in range(4):
                cls.append([-x[cube[t]] for t in range(8) if t not in (p, 7 - p)])
    Lmax = max(1, N // 4)
    g = [[None] + [pool.id(("g", u, l)) for l in range(1, Lmax + 1)] for u in range(N)]
    for u in range(N):
        for l in range(1, Lmax):
            cls.append([-g[u][l + 1], g[u][l]])
        end = pool.id(("end", u))
        nb = [u ^ (1 << j) for j in range(n)]
        for a, b in itertools.combinations(nb, 2):
            cls.append([-end, -x[a], -x[b]])
        sup = []
        for w in nb:
            s = pool.id(("s", u, w))
            sup.append(s)
            cls.append([-s, x[w]])
            cls.append([-s, g[u][1]])
            for l in range(1, Lmax):
                cls.append([-s, -g[w][l], g[u][l + 1]])
            cls.append([-s, -g[w][Lmax]])
        cls.append([-x[u], end] + sup)
    top = pool.top
    for enc in (CardEnc.atleast(lits=ys, bound=E, top_id=top, encoding=EncType.kmtotalizer),):
        cls += enc.clauses
        top = max(top, enc.nv)
    if n >= 4:
        enc = CardEnc.atmost(lits=x, bound=H, top_id=top, encoding=EncType.kmtotalizer)
        cls += enc.clauses
        top = max(top, enc.nv)
    enc = CardEnc.equals(lits=x + [-y for y in ys], bound=k + len(ys), top_id=top, encoding=EncType.kmtotalizer)
    cls += enc.clauses
    top = max(top, enc.nv)
    pool.occupy(pool.top + 1, top)
    assert E >= 1
    cls += [[x[0]], [x[1]]] + [[-x[1 << j]] for j in range(1, n)]
    if lex:
        for i in range(1, n - 1):
            j = i + 1

            def sw(u):
                bi, bj = (u >> i) & 1, (u >> j) & 1
                u &= ~(1 << i) & ~(1 << j)
                return u | (bj << i) | (bi << j)
            cls += lex_geq(pool, [x[u] for u in range(N)], [x[sw(u)] for u in range(N)], (i, j))
    return x, cls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True, help="edge target (at least)")
    ap.add_argument("--nolex", action="store_true")
    ap.add_argument("--solver", default="cadical153")
    a = ap.parse_args()
    t0 = time.time()
    x, cls = build(a.n, a.k, a.E, not a.nolex)
    with Solver(name=a.solver, bootstrap_with=cls) as s:
        ok = s.solve()
        res = "SAT" if ok else "UNSAT"
        chosen = [u for u in range(1 << a.n) if s.get_model()[x[u] - 1] > 0] if ok else None
    print("n=%d k=%d E>=%d lex=%s: %s in %.1fs" % (a.n, a.k, a.E, not a.nolex, res, time.time() - t0), flush=True)
    if chosen:
        print("witness:", chosen)


if __name__ == "__main__":
    main()

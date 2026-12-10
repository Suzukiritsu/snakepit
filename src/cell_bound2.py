#!/usr/bin/env python3
"""Model v2 of "a snakepit in Q_n with exactly k components and at least E edges" (UNSAT proves L(n,k) <= E-1).

Base, as in cell_bound.py: x_v vertex chosen; y_uv <-> x_u & x_v; max degree 2; every square has <= 3 chosen vertices; no
induced 6-cycle inside a 3-subcube; exact acyclicity by the level encoding; sum y >= E; V - E = k (as
sum x + sum(not y) = k + |edges|); sum x <= 2^(n-1).

Added constraints, true of every snakepit (so they lose nothing):
  Subcube bounds. The pit restricted to a subcube of dimension d is a snakepit of that subcube (an induced subgraph of a
  linear forest is a linear forest), so it has at most Lambda(d) edges and at most 2^(d-1) vertices. Used for
  max(4, n-3) <= d <= n-1, with Lambda(4..7) = 7, 13, 26, 52 (exact values from the source paper, App. D; d = 7 is its
  computer-assisted Q7 result) and the forest bound (Huang; at d = 4 by the paper's enumeration).
Symmetry breaking (replaces cell_bound's; every pit has an image under a cube automorphism that satisfies all of it):
  - c_i = number of pit edges along coordinate i. Permuting coordinates permutes the c_i, so we may require
    c_0 <= c_1 <= ... <= c_{n-1} (encoded with exact unary counters: c_i >= t implies c_{i+1} >= t).
  - Translations do not change any c_i, so we may then also require that vertex 0 is in the pit with at most one chosen
    neighbour (every non-empty forest has a vertex of degree <= 1).
Split handles (exact unary counters, usable as assumptions): c_0 and e(A) = number of pit edges inside the half
A = {v : bit 0 of v is 0}. With c_0 the smallest count, E = e(A) + e(B) + c_0 and e(A), e(B) <= Lambda(n-1).
"""
import argparse
import itertools
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

LAMBDA = {1: 1, 2: 2, 3: 4, 4: 7, 5: 13, 6: 26, 7: 52, 8: 104}   # 8: Lambda(8) <= 104, assumed; read only when n = 9 (subcubes have d <= n - 1)


def unary(pool, cls, lits):
    """Exact unary counter: returns o with o[t-1] <-> (sum of lits >= t), t = 1..len(lits)."""
    if len(lits) == 1:
        return [lits[0]]
    h = len(lits) // 2
    a, b = unary(pool, cls, lits[:h]), unary(pool, cls, lits[h:])
    r = [pool.id() for _ in range(len(a) + len(b))]
    for i in range(len(a) + 1):
        for j in range(len(b) + 1):
            if i + j >= 1:                         # a >= i and b >= j  ->  r >= i + j
                cls.append([r[i + j - 1]] + ([-a[i - 1]] if i else []) + ([-b[j - 1]] if j else []))
            if i + j + 1 <= len(r):                # a <= i and b <= j  ->  r <= i + j
                cls.append([-r[i + j]] + ([a[i]] if i < len(a) else []) + ([b[j]] if j < len(b) else []))
    return r


def subcubes(n, d):
    """All subcubes of dimension d: (free coordinates, base vertex with zeros on the free coordinates)."""
    for free in itertools.combinations(range(n), d):
        fixed = [j for j in range(n) if j not in free]
        for bits in range(1 << len(fixed)):
            base = 0
            for t, j in enumerate(fixed):
                if (bits >> t) & 1:
                    base |= 1 << j
            yield free, base


def build(n, k, E, sub=True, sort=True):
    N, H = 1 << n, 1 << (n - 1)
    pool = IDPool()
    x = [pool.id(("x", u)) for u in range(N)]
    cls = []
    y, ys, ycoord = {}, [], [[] for _ in range(n)]
    for u in range(N):
        for j in range(n):
            w = u ^ (1 << j)
            if u < w:
                e = pool.id(("y", u, w))
                y[(u, w)] = e
                ys.append(e)
                ycoord[j].append(e)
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

    def card(enc):
        cls.extend(enc.clauses)
        pool.occupy(pool.top + 1, enc.nv)
        pool.top = max(pool.top, enc.nv)

    card(CardEnc.atleast(lits=ys, bound=E, top_id=pool.top, encoding=EncType.kmtotalizer))
    if n >= 4:
        card(CardEnc.atmost(lits=x, bound=H, top_id=pool.top, encoding=EncType.kmtotalizer))
    card(CardEnc.equals(lits=x + [-e for e in ys], bound=k + len(ys), top_id=pool.top, encoding=EncType.kmtotalizer))
    nsub = 0
    if sub:
        for d in range(max(4, n - 3), n):
            for free, base in subcubes(n, d):
                verts = [base | sum(((m >> t) & 1) << j for t, j in enumerate(free)) for m in range(1 << d)]
                vs = set(verts)
                edges = [y[(u, u ^ (1 << j))] for u in verts for j in free if (u >> j) & 1 == 0 and (u ^ (1 << j)) in vs]
                card(CardEnc.atmost(lits=edges, bound=LAMBDA[d], top_id=pool.top, encoding=EncType.seqcounter))
                card(CardEnc.atmost(lits=[x[u] for u in verts], bound=1 << (d - 1), top_id=pool.top,
                                    encoding=EncType.seqcounter))
                nsub += 1
    cnt = [unary(pool, cls, ycoord[j]) for j in range(n)]          # cnt[j][t-1] <-> c_j >= t
    if sort:
        for j in range(n - 1):
            for t in range(len(cnt[j])):
                cls.append([-cnt[j][t], cnt[j + 1][t]])
    # translation: vertex 0 chosen with at most one chosen neighbour
    cls.append([x[0]])
    for a, b in itertools.combinations([x[1 << j] for j in range(n)], 2):
        cls.append([-a, -b])
    half = [y[(u, u ^ (1 << j))] for u in range(N) if u & 1 == 0 for j in range(1, n) if (u >> j) & 1 == 0]
    eA = unary(pool, cls, half)                                    # eA[t-1] <-> e(A) >= t
    return {"x": x, "c0": cnt[0], "eA": eA, "cls": cls, "nsub": nsub, "pool": pool, "y": y, "cnt": cnt}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--nosub", action="store_true")
    ap.add_argument("--nosort", action="store_true")
    ap.add_argument("--solver", default="cadical153")
    a = ap.parse_args()
    t0 = time.time()
    m = build(a.n, a.k, a.E, not a.nosub, not a.nosort)
    tb = time.time() - t0
    with Solver(name=a.solver, bootstrap_with=m["cls"]) as s:
        ok = s.solve()
        chosen = [u for u in range(1 << a.n) if s.get_model()[m["x"][u] - 1] > 0] if ok else None
    print("v2 n=%d k=%d E>=%d sub=%s sort=%s: %s in %.1fs (build %.1fs, %d clauses, %d subcubes)" %
          (a.n, a.k, a.E, not a.nosub, not a.nosort, "SAT" if ok else "UNSAT", time.time() - t0, tb,
           len(m["cls"]), m["nsub"]), flush=True)
    if chosen:
        print("witness:", chosen)


if __name__ == "__main__":
    main()

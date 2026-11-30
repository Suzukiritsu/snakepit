#!/usr/bin/env python3
"""SAT test of "is there a snakepit in Q_n with at least E edges (optionally: exactly k components / v vertices)?"

UNSAT proves L(n,k) < E (or Lambda(n) < E when k is free). SAT returns a witness.

Encoding (CaDiCaL via PySAT):
  x_v  vertex v chosen;  y_uv <-> x_u & x_v  for every cube edge
  degree <= 2:   for every v and every 3 neighbours a,b,c:  not(x_v & x_a & x_b & x_c)
  no 4-cycles:   every square has <= 3 chosen vertices
  no 6-cycles:   in every 3-subcube, not (all six vertices off an antipodal pair)
  longer cycles: added lazily -- solve, find induced cycles in the model, forbid each, re-solve (incremental)
  cardinalities: sum y >= E; sum x <= 2^(n-1) (forest bound, n >= 4); optional sum x = v or sum x - sum y = k
Symmetry breaking (valid when E >= 2, so some vertex has degree 2 or the pit has a path of length >= 2... see
--sym): vertex 0 chosen with chosen neighbours exactly {1, 2}; plus lex-leader constraints for the transpositions
of coordinates (0 1) and (j j+1), j >= 2, which fix that local pattern.
"""
import argparse
import itertools
import sys
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


def lex_leq(pool, a, b, tag):
    """Clauses for the bit-vector a <=_lex b (a[0] most significant). Standard chain encoding."""
    cls = []
    # e_i: a[0..i-1] == b[0..i-1]
    prev = None
    for i, (ai, bi) in enumerate(zip(a, b)):
        if ai == bi:
            continue
        cond = [] if prev is None else [-prev]
        # if equal so far, then a_i <= b_i
        cls.append(cond + [-ai, bi])
        e = pool.id(("eq", tag, i))
        # e -> prev & (a_i == b_i)   (only this direction is needed)
        if prev is not None:
            cls.append([-e, prev])
        cls.append([-e, -ai, bi])
        cls.append([-e, ai, -bi])
        # prev & (a_i == b_i) -> e
        cls.append(cond + [ai, bi, e])
        cls.append(cond + [-ai, -bi, e])
        prev = e
    return cls


def build(n, E, k=None, v=None, sym=True, acyc="lazy"):
    N = 1 << n
    pool = IDPool()
    x = [pool.id(("x", u)) for u in range(N)]
    cls = []
    y = {}
    for u in range(N):
        for j in range(n):
            w = u ^ (1 << j)
            if u < w:
                e = pool.id(("y", u, w))
                y[(u, w)] = e
                cls += [[-e, x[u]], [-e, x[w]], [e, -x[u], -x[w]]]
    for u in range(N):
        nb = [x[u ^ (1 << j)] for j in range(n)]
        for a, b, c in itertools.combinations(nb, 3):
            cls.append([-x[u], -a, -b, -c])
    for u in range(N):
        for i, j in itertools.combinations(range(n), 2):
            if not (u >> i) & 1 and not (u >> j) & 1:
                cls.append([-x[u], -x[u | 1 << i], -x[u | 1 << j], -x[u | 1 << i | 1 << j]])
    for u in range(N):
        for i, j, l in itertools.combinations(range(n), 3):
            if (u >> i) & 1 or (u >> j) & 1 or (u >> l) & 1:
                continue
            cube = [u | (a << i) | (b << j) | (c << l) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
            for p in range(4):  # antipodal pairs (p, 7-p) in local coordinates
                q = 7 - p
                six = [cube[t] for t in range(8) if t not in (p, q)]
                cls.append([-x[t] for t in six])
    if acyc == "level":
        # exact acyclicity: every chosen vertex is a path end (<= 1 chosen neighbour) or points to a chosen
        # neighbour with a strictly smaller level (order-encoded: g[v][l] = level(v) >= l). A cycle has no
        # ends, so the pointers would descend forever around it; a path is labelled by distance to its nearer end.
        Lmax = {4: 4, 5: 7, 6: 14, 7: 26, 8: 50, 9: 96}.get(n, N // 4)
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
                s_ = pool.id(("s", u, w))
                sup.append(s_)
                cls.append([-s_, x[w]])
                cls.append([-s_, g[u][1]])
                for l in range(1, Lmax):
                    cls.append([-s_, -g[w][l], g[u][l + 1]])
                cls.append([-s_, -g[w][Lmax]])
            cls.append([-x[u], end] + sup)
    ys = list(y.values())
    top = pool.top
    card = CardEnc.atleast(lits=ys, bound=E, top_id=top, encoding=EncType.kmtotalizer)
    cls += card.clauses
    pool.occupy(top + 1, card.nv)
    top = max(top, card.nv)
    if n >= 4:
        c2 = CardEnc.atmost(lits=x, bound=N // 2, top_id=top, encoding=EncType.kmtotalizer)
        cls += c2.clauses
        top = max(top, c2.nv)
    if v is not None:
        c3 = CardEnc.equals(lits=x, bound=v, top_id=top, encoding=EncType.kmtotalizer)
        cls += c3.clauses
        top = max(top, c3.nv)
        if k is not None:
            c4 = CardEnc.equals(lits=ys, bound=v - k, top_id=top, encoding=EncType.kmtotalizer)
            cls += c4.clauses
            top = max(top, c4.nv)
    pool.occupy(pool.top + 1, top)
    if sym:
        cls += [[x[0]], [x[1]], [x[2]]] + [[-x[1 << j]] for j in range(2, n)]
        perms = [(0, 1)] + [(j, j + 1) for j in range(2, n - 1)]
        for (i, j) in perms:
            def sw(u):
                bi, bj = (u >> i) & 1, (u >> j) & 1
                u &= ~(1 << i) & ~(1 << j)
                return u | (bj << i) | (bi << j)
            order = list(range(N))
            a = [x[u] for u in order]
            b = [x[sw(u)] for u in order]
            # lex-leader with 1 > 0 preferred first: require a >=_lex b, i.e. b <=_lex a
            cls += lex_leq(pool, b, a, (i, j))
    return pool, x, y, cls


def induced_cycles(n, chosen):
    """Return the vertex sets of the cycles of the induced subgraph (max degree <= 2 assumed)."""
    s = set(chosen)
    adj = {u: [u ^ (1 << j) for j in range(n) if (u ^ (1 << j)) in s] for u in s}
    seen, cycles = set(), []
    for u in s:
        if u in seen:
            continue
        comp, stack = [], [u]
        seen.add(u)
        while stack:
            a = stack.pop()
            comp.append(a)
            for b in adj[a]:
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        edges = sum(len(adj[a]) for a in comp) // 2
        if edges >= len(comp):
            cycles.append(comp)
    return cycles


def run(n, E, k=None, v=None, sym=True, solver="cadical153", acyc="lazy", verbose=True):
    pool, x, y, cls = build(n, E, k, v, sym, acyc)
    t0 = time.time()
    rounds = cuts = 0
    with Solver(name=solver, bootstrap_with=cls) as s:
        while True:
            rounds += 1
            ok = s.solve()
            if not ok:
                return "UNSAT", None, time.time() - t0, rounds, cuts
            model = set(l for l in s.get_model() if l > 0)
            chosen = [u for u in range(1 << n) if x[u] in model]
            cyc = induced_cycles(n, chosen)
            if not cyc:
                return "SAT", chosen, time.time() - t0, rounds, cuts
            for c in cyc:
                s.add_clause([-x[u] for u in c])
                cuts += 1
            if verbose and rounds % 50 == 0:
                print("  round %d, cuts %d, %.0fs" % (rounds, cuts, time.time() - t0), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--E", type=int, required=True, help="edge target (at least)")
    ap.add_argument("--k", type=int)
    ap.add_argument("--v", type=int)
    ap.add_argument("--nosym", action="store_true")
    ap.add_argument("--acyc", default="level", choices=["lazy", "level"])
    ap.add_argument("--solver", default="cadical153")
    a = ap.parse_args()
    res, chosen, secs, rounds, cuts = run(a.n, a.E, a.k, a.v, not a.nosym, a.solver, a.acyc)
    print("n=%d E>=%d k=%s v=%s sym=%s acyc=%s: %s in %.1fs (%d solves, %d cycle cuts)" %
          (a.n, a.E, a.k, a.v, not a.nosym, a.acyc, res, secs, rounds, cuts), flush=True)
    if chosen:
        print("witness:", chosen)


if __name__ == "__main__":
    main()

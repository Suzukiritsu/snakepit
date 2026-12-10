#!/usr/bin/env python3
"""Model v4 = model v3 (cell_bound3.py) + two optional families of valid constraints, for the Q7 speed-up tests.

Both families hold for every snakepit, so adding them never removes a solution:

  parity (adapted from Kunt, Koch and Park, arXiv:2611.25268, eq. (12), which states the even/odd balance for coils):
    every edge of Q_n joins an even-weight and an odd-weight vertex, and every vertex of a snakepit lies on at most two
    pit edges, so a part of the pit with e edges has at least ceil(e/2) even and at least ceil(e/2) odd vertices.
    Equivalently |#odd - #even| <= #components. Applied to the whole pit and to each half A, B, whose edge counts are
    fixed in every sub-case (cube3.py), so it becomes unit clauses on exact unary counters of the parity classes.

  rows: the restriction of a snakepit to a subcube of dimension d is a snakepit of that subcube (an induced subgraph of
    a linear forest is a linear forest) with v vertices, e edges and v - e components, so e <= L(d, v - e). v2/v3 only
    use e <= Lambda(d) and v <= 2^(d-1) separately; here every pair (v, e) with v >= 1 that violates e <= L(d, v - e)
    (or e >= v) is forbidden on exact unary counters, for every subcube of each requested dimension. L(4, .), L(5, .)
    and L(6, .) are the exact rows (source paper, App. D; exhaustive for d <= 6).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import cell_bound2  # noqa: E402
import cell_bound3  # noqa: E402

LROW = {
    4: [7, 6, 5, 4, 2, 0, 0, 0],
    5: [13, 12, 12, 12, 10, 10, 8, 8, 6, 4, 2, 2, 0, 0, 0, 0],
    6: [26, 26, 25, 24, 24, 24, 24, 24, 22, 20, 20, 20, 18, 16, 16, 16, 14, 12, 10, 8, 8, 6, 4, 4, 2, 2, 2, 0, 0, 0,
        0, 0],
}


def popcount(u):
    return bin(u).count("1")


def row_ok(d, v, e):
    """True iff a snakepit of Q_d can have v vertices and e edges (v >= 1)."""
    k = v - e
    if k < 1 or v > (1 << (d - 1)):
        return False
    return e <= LROW[d][k - 1]


def exact_pair_clause(V, Ecnt, v, e):
    """Clause forbidding (count of V == v and count of Ecnt == e) on exact unary counters (o[t-1] <-> count >= t)."""
    c = []
    if v >= 1:
        c.append(-V[v - 1])
    if v < len(V):
        c.append(V[v])
    if e >= 1:
        c.append(-Ecnt[e - 1])
    if e < len(Ecnt):
        c.append(Ecnt[e])
    return c


def quarter_splits(d, v, e, k):
    """Second-level split of a half (a Q_{d+1} with v vertices, e edges, k components) along coordinate 1 into two
    Q_d quarters: all (c, k0, e0) allowed by e = e0 + e1 + c, k = k0 + k1 - c, c <= 2 k0, c <= 2 k1,
    e_i <= L(d, k_i), v_i = e_i + k_i <= 2^(d-1) (the same facts as the first split, cube3.py, one level down)."""
    if v == 0:
        return [(0, 0, 0)]
    out = []
    for c in range(0, e + 1):
        for k0 in range(0, k + c + 1):
            k1 = k + c - k0
            if k1 < 0 or c > 2 * k0 or c > 2 * k1:
                continue
            for e0 in range(0, e - c + 1):
                e1 = e - c - e0
                v0, v1 = e0 + k0, e1 + k1
                if v0 > (1 << (d - 1)) or v1 > (1 << (d - 1)):
                    continue
                if k0 == 0 and e0 > 0 or k1 == 0 and e1 > 0:
                    continue
                if k0 > 0 and e0 > LROW[d][k0 - 1] or k1 > 0 and e1 > LROW[d][k1 - 1]:
                    continue
                out.append((c, k0, e0))
    return out


def build(n, k, E, lex=True, parity=False, rows=(), quarter=False, ties=False, dom=False, noiso=False):
    m = cell_bound3.build(n, k, E, lex=lex)
    pool, cls, x, y = m["pool"], m["cls"], m["x"], m["y"]
    N = 1 << n
    if dom:
        # Domination (candidate, not adopted): valid only when L(n, k+1) <= E - 1 is already known. A pit with k
        # components and exactly E edges and a vertex outside N[pit] would give k+1 components and E edges.
        for v in range(N):
            cls.append([x[v]] + [x[v ^ (1 << j)] for j in range(n)])
    if noiso:
        # No isolated vertex (candidate, small-k hunt; not adopted): valid when L(n, k-1) <= E - 1 is known (for
        # n = 8, by induction on k from L(8, 1) = 98). Removing an isolated vertex of a pit with k components and
        # exactly E edges would give k-1 components and E edges. Invariant under cube automorphisms, so it keeps
        # the symmetry breaking valid; and an exact-E pit (cube3 --exactE) with an isolated vertex is excluded the same way.
        for v in range(N):
            cls.append([-x[v]] + [x[v ^ (1 << j)] for j in range(n)])
    if ties:
        # Tie-breaking for coordinate swaps. v2 sorts the direction counts c_0 <= ... <= c_{n-1} and makes vertex 0 an
        # end; v3 adds x >=_lex (x translated by u) for every end u. Swapping coordinates j and j+1 when c_j = c_{j+1}
        # keeps both v2 properties (it fixes vertex 0), so the lexicographically largest image of a pit over all
        # automorphisms that keep the v2 properties satisfies every v3 constraint and also x >=_lex (x with j, j+1
        # swapped) whenever c_j = c_{j+1}. Valid together with v3: that image always exists.
        cnt = m["cnt"]
        for j in range(n - 1):
            a, b = cnt[j], cnt[j + 1]
            ds = []
            for t in range(min(len(a), len(b))):
                d = pool.id(("tie_d", j, t))          # d -> c_{j+1} >= t+1 and c_j < t+1 (strictly larger at level t)
                cls.append([-d, b[t]])
                cls.append([-d, -a[t]])
                ds.append(d)
            z = pool.id(("tie_z", j))                  # c_j = c_{j+1} -> z: if no level is strict, every d is false
            cls.append([z] + ds)
            sw = lambda v: v if ((v >> j) & 1) == ((v >> (j + 1)) & 1) else v ^ (3 << j)
            cell_bound3.lex_geq_if(pool, cls, [x[v] for v in range(N)], [x[sw(v)] for v in range(N)], z,
                                   ("tie", j))
    if quarter:
        # counters for the second-level split of half A (bit 0 = 0) along coordinate 1: quarter A0 (bit 1 = 0)
        A0 = [u for u in range(N) if u & 3 == 0]
        m["vA0"] = cell_bound2.unary(pool, cls, [x[u] for u in A0])
        m["eA0"] = cell_bound2.unary(pool, cls, [y[(u, u ^ (1 << j))] for u in A0 for j in range(2, n)
                                                  if (u >> j) & 1 == 0])
        m["c1A"] = cell_bound2.unary(pool, cls, [y[(u, u | 2)] for u in A0])
    if parity:
        A = [u for u in range(N) if u & 1 == 0]
        B = [u for u in range(N) if u & 1 == 1]
        m["evA"] = cell_bound2.unary(pool, cls, [x[u] for u in A if popcount(u) % 2 == 0])
        m["odA"] = cell_bound2.unary(pool, cls, [x[u] for u in A if popcount(u) % 2 == 1])
        m["evB"] = cell_bound2.unary(pool, cls, [x[u] for u in B if popcount(u) % 2 == 0])
        m["odB"] = cell_bound2.unary(pool, cls, [x[u] for u in B if popcount(u) % 2 == 1])
        m["ev"] = cell_bound2.unary(pool, cls, [x[u] for u in range(N) if popcount(u) % 2 == 0])
        m["od"] = cell_bound2.unary(pool, cls, [x[u] for u in range(N) if popcount(u) % 2 == 1])
        # in clause form for the halves (true in every model): e(X) >= 2t+1 -> each parity class of X has >= t+1
        for ecnt, pc in ((m["eA"], ("evA", "odA")), (m["eB"], ("evB", "odB"))):
            for key in pc:
                cnt = m[key]
                for t in range(len(cnt)):
                    if 2 * t < len(ecnt):
                        cls.append([-ecnt[2 * t], cnt[t]])
    nrow = 0
    for d in rows:
        if d >= n:
            continue
        for free, base in cell_bound2.subcubes(n, d):
            verts = [base | sum(((mm >> t) & 1) << j for t, j in enumerate(free)) for mm in range(1 << d)]
            vs = set(verts)
            elits = [y[(u, u ^ (1 << j))] for u in verts for j in free if (u >> j) & 1 == 0 and (u ^ (1 << j)) in vs]
            V = cell_bound2.unary(pool, cls, [x[u] for u in verts])
            Ec = cell_bound2.unary(pool, cls, elits)
            for v in range(1, len(V) + 1):
                for e in range(0, min(v, len(Ec)) + 1):
                    if not row_ok(d, v, e):
                        cls.append(exact_pair_clause(V, Ec, v, e))
            nrow += 1
    m["nrow"] = nrow
    return m


def subcase_units(m, r, parity=False):
    """Unit literals fixing one cube3.py sub-case r (and, with parity, the parity-class lower bounds it implies)."""
    from cube2 import count_assumptions
    units = []
    for key in ("c0", "eA", "vA", "eB", "vB"):
        units += count_assumptions(m[key], r[key])
    units += [m["x"][v] if b else -m["x"][v] for v, b in r["cube"]]
    if parity:
        def atleast(counter, t):
            return [] if t <= 0 else [counter[t - 1]]
        half_eA, half_eB, half_E = (r["eA"] + 1) // 2, (r["eB"] + 1) // 2, (r["Ef"] + 1) // 2
        units += atleast(m["evA"], half_eA) + atleast(m["odA"], half_eA)
        units += atleast(m["evB"], half_eB) + atleast(m["odB"], half_eB)
        units += atleast(m["ev"], half_E) + atleast(m["od"], half_E)
    return units


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--nolex", action="store_true")
    ap.add_argument("--parity", action="store_true")
    ap.add_argument("--rows", default="", help="comma-separated subcube dimensions, e.g. 4,5")
    ap.add_argument("--solver", default="cadical153")
    a = ap.parse_args()
    from pysat.solvers import Solver
    rows = tuple(int(t) for t in a.rows.split(",") if t)
    t0 = time.time()
    m = build(a.n, a.k, a.E, lex=not a.nolex, parity=a.parity, rows=rows)
    tb = time.time() - t0
    with Solver(name=a.solver, bootstrap_with=m["cls"]) as s:
        ok = s.solve()
        chosen = [u for u in range(1 << a.n) if s.get_model()[m["x"][u] - 1] > 0] if ok else None
    print("v4 n=%d k=%d E>=%d lex=%s parity=%s rows=%s: %s in %.1fs (build %.1fs, %d clauses, %d row subcubes)" %
          (a.n, a.k, a.E, not a.nolex, a.parity, rows, "SAT" if ok else "UNSAT", time.time() - t0, tb, len(m["cls"]),
           m["nrow"]), flush=True)
    if chosen:
        print("witness:", chosen)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Upper bounds on L(n,k) for large k from vertex isoperimetry (exact integer logic, standard library only).

Claim. Let n >= 5 and let S be a set of vertices of Q_n inducing a subgraph with maximum degree <= 2, with |S| - e(S) = k
(for a snakepit, k is the number of components) and e(S) >= E edges. Put h_d(s) = |N[C_s]| - s, where C_s is the
initial segment of size s of the simplicial order on Q_d and N[.] is the closed neighbourhood. If
    min { h_{n-1}(s) : floor((E-1)/2) + 1 <= s <= 2^(n-2) }  >  2^(n-1) - k,
then no such S exists, so L(n,k) <= E - 1.

Proof. Split S into its even-weight part A and odd-weight part B. Q_n is bipartite and degrees in S are at most 2, so
e(S) <= 2|A| and e(S) <= 2|B|; let X be the smaller of A and B: |X| >= ceil(E/2) and |X| <= |S|/2 <= 2^(n-2) by the
forest bound |S| <= 2^(n-1) (Huang's sensitivity theorem, n >= 5). Say X = B (the other case is symmetric). Every vertex
of N(B) is even; those outside A lie in the even class minus A, and each vertex of N(B) inside A is the A-end of an
edge of S, so |N(B) cap A| <= e(S). Hence |A| <= 2^(n-1) - |N(B)| + e(S), and k = |A| + |B| - e(S)
<= 2^(n-1) - (|N(B)| - |B|). Deleting the last coordinate maps each parity class bijectively onto Q_{n-1} and maps N(B)
onto N[p(B)], so |N(B)| - |B| = |N[Y]| - |Y| for a set Y of size |B| in Q_{n-1}; Harper's vertex-isoperimetric theorem
(1966) gives |N[Y]| - |Y| >= h_{n-1}(|Y|). So 2^(n-1) - k >= h_{n-1}(|X|) for some allowed |X|, contradicting the
hypothesis.

  tail_bound.py [--table master_table.csv] [--n 8 9]
prints, for each n, the cells where the bound equals the table's lower bound (so the table value is exact).
Self-check: for d <= 4 the minimum of |N[Y]| - |Y| over all Y of each size is compared with h_d (brute force).
"""
import argparse
import csv
import functools
import itertools
import os


def simplicial_order(d):
    def cmp(x, y):
        wx, wy = bin(x).count("1"), bin(y).count("1")
        if wx != wy:
            return wx - wy
        if x == y:
            return 0
        low = (x ^ y) & -(x ^ y)
        return -1 if x & low else 1
    return sorted(range(1 << d), key=functools.cmp_to_key(cmp))


def h(d):
    """h[s-1] = |N[C_s]| - s for s = 1..2^d."""
    closed, out = set(), []
    for s, v in enumerate(simplicial_order(d), 1):
        closed.add(v)
        closed.update(v ^ (1 << j) for j in range(d))
        out.append(len(closed) - s)
    return out


def self_check():
    for d in range(1, 5):
        hd = h(d)
        best = {}
        for mask in range(1, 1 << (1 << d)):
            Y = [v for v in range(1 << d) if mask >> v & 1]
            closed = set(Y) | {v ^ (1 << j) for v in Y for j in range(d)}
            s = len(Y)
            best[s] = min(best.get(s, 10 ** 9), len(closed) - s)
        assert all(best[s] == hd[s - 1] for s in best), (d, best, hd)


def max_edges_bound(n, k, hn):
    """Smallest E0 such that the claim rules out every E >= E0 (None if it rules out nothing)."""
    H = 1 << (n - 1)
    for E in range(0, H - k + 2):
        lo, hi = (E - 1) // 2 + 1, 1 << (n - 2)
        if E >= 1 and lo <= hi and min(hn[s - 1] for s in range(lo, hi + 1)) > H - k:
            return E
    return None


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=os.path.join(here, "third_party", "Snake-in-the-Box", "Snakepits",
                                                     "master_table.csv"))
    ap.add_argument("--n", type=int, nargs="+", default=[8, 9])
    a = ap.parse_args()
    self_check()
    table = {}
    with open(a.table) as f:
        for row in csv.DictReader(f):
            table[(int(row["n"]), int(row["k"]))] = int(row["lower"])
    for n in a.n:
        hn = h(n - 1)
        exact = []
        for k in range(1, (1 << (n - 1)) + 1):
            E0 = max_edges_bound(n, k, hn)
            if E0 is not None and E0 - 1 == table[(n, k)]:
                exact.append(k)
        print("n=%d: L(n,k) = table value proved for k in %s (%d cells)" % (n, exact, len(exact)))


if __name__ == "__main__":
    main()

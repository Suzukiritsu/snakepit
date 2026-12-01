"""Numerical checks for the proof of the snakepit-tail statement.

Vertices of Q_d are ints; coordinate i (1-based) is bit (d - i), so coordinate 1 is the
most significant bit and the bit string reads left to right as coordinates 1..d.
"""
from math import comb

def bits(x, d):
    return [(x >> (d - 1 - i)) & 1 for i in range(d)]

def simplicial_order(d):
    # x before y if |x| < |y|, or equal weight and x has the 1 at the first differing coordinate,
    # i.e. x is lexicographically LARGER as a bit string.
    return sorted(range(1 << d), key=lambda x: (bin(x).count("1"), [-b for b in bits(x, d)]))

def h_table(d):
    """h[s] = |N[C_s]| - s for s = 0..2^d, computed from the definition."""
    order = simplicial_order(d)
    inN = bytearray(1 << d)
    cnt = 0
    h = [0]
    for s, v in enumerate(order, start=1):
        for w in [v] + [v ^ (1 << i) for i in range(d)]:
            if not inN[w]:
                inN[w] = 1
                cnt += 1
        h.append(cnt - s)
    return h

def g(n, j):
    return 0 if j == 0 else comb(n - 1, 2) - comb(n - j, 2) + n - j

ok = True
def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print("FAIL:", msg)

# T2 example and order example
order3 = simplicial_order(3)
check(["".join(map(str, bits(x, 3))) for x in order3] == ["000","100","010","001","110","101","011","111"], "Q3 order")
check(h_table(3)[1:] == [3, 4, 4, 3, 3, 2, 1, 0], "h_3 example")

DMAX = 14
H = {d: h_table(d) for d in range(4, DMAX + 1)}
for d in range(4, DMAX + 1):
    h = H[d]
    # Lemma 2.1: closed form for 1 <= s <= d+1
    for s in range(1, d + 2):
        check(h[s] == comb(d, 2) - comb(d + 1 - s, 2) + d + 1 - s, f"Lemma 2.1 d={d} s={s}")
    # Lemma 2.3: h_d(s) >= C(d,2) for d-2 <= s <= 2^(d-1)
    rng = range(d - 2, 2 ** (d - 1) + 1)
    mn = min(h[s] for s in rng)
    check(mn >= comb(d, 2), f"Lemma 2.3 d={d}: min {mn} < {comb(d,2)}")
    argmins = [s for s in rng if h[s] == mn]
    print(f"d={d:2d}: min h_d on [d-2, 2^(d-1)] = {mn} (C(d,2) = {comb(d,2)}), attained at s in {argmins[:6]}")

for n in range(5, DMAX + 2):
    d = n - 1
    h = H[d]
    gs = [g(n, j) for j in range(0, n - 2)]
    check(all(gs[i] < gs[i + 1] for i in range(len(gs) - 1)), f"g increasing n={n}")
    check(gs[-1] == comb(n - 1, 2), f"g(n-3) n={n}")
    for j in range(1, n - 2):
        check(g(n, j) == h[j], f"g = h_(n-1) n={n} j={j}")
    # what the upper bound needs: min over s in [j+1, 2^(n-2)] of h_(n-1)(s) >= g(j+1)
    for j in range(0, n - 3):
        check(min(h[s] for s in range(j + 1, 2 ** (n - 2) + 1)) >= g(n, j + 1), f"upper bound n={n} j={j}")

# The table of Orland et al. (arXiv:2607.15270) in the range of the theorem
data = {
    5: [(0, 13, 16), (2, 11, 12)],
    6: [(0, 28, 32), (2, 25, 27), (4, 23, 24)],
    7: [(0, 59, 64), (2, 55, 58), (4, 52, 54), (6, 50, 51)],
    8: [(0, 122, 128), (2, 117, 121), (4, 113, 116), (6, 110, 112), (8, 108, 109)],
    9: [(0, 249, 256), (2, 243, 248), (4, 238, 242), (6, 234, 237), (8, 231, 233), (10, 229, 230)],
}
for n, rows in data.items():
    mine = []
    for j in range(0, n - 3):
        ks = [k for k in range(1, 2 ** (n - 1) + 1) if g(n, j) <= 2 ** (n - 1) - k < g(n, j + 1)]
        mine.append((2 * j, min(ks), max(ks)))
    check(mine == rows, f"data table n={n}: {mine} vs {rows}")

# Construction (Section 4): build S, check snakepit, k components, 2j edges
def construction(n, j, k):
    E = lambda i: 1 << (n - i)          # unit vector e_i (coordinate i)
    even = [x for x in range(1 << n) if bin(x).count("1") % 2 == 0]
    B = [E(i) for i in range(1, j + 1)]
    NB = set()
    for b in B:
        for i in range(n):
            NB.add(b ^ (1 << i))
    keep = {E(i) ^ E(n - 1) for i in range(1, j + 1)} | {E(i) ^ E(n) for i in range(1, j + 1)}
    A = [a for a in even if a not in NB] + sorted(keep)
    S = set(A) | set(B)
    m = 2 ** (n - 1) - k
    remove = m - g(n, j)
    iso = [a for a in even if a not in NB]
    assert 0 <= remove <= len(iso)
    for a in iso[:remove]:
        S.discard(a)
    return S

def snakepit_stats(S, n):
    parent = {v: v for v in S}
    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    edges = 0
    for v in S:
        deg = 0
        for i in range(n):
            w = v ^ (1 << i)
            if w in S:
                deg += 1
                if v < w:
                    edges += 1
                    parent[find(v)] = find(w)
        if deg > 2:
            return None
    comps = len({find(v) for v in S})
    if edges != len(S) - comps:   # a forest iff e = |S| - (number of components)
        return None
    return comps, edges

for n in range(5, 13):
    for j in range(0, n - 3):
        for k in range(1, 2 ** (n - 1) + 1):
            if g(n, j) <= 2 ** (n - 1) - k < g(n, j + 1):
                st = snakepit_stats(construction(n, j, k), n)
                check(st == (k, 2 * j), f"construction n={n} j={j} k={k}: {st}")

print("ALL CHECKS PASSED" if ok else "SOME CHECK FAILED")

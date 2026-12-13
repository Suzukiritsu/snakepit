"""Random small-mask instances for cross-checking the solver against brute force.

Usage: python3 gen_small.py SEED COUNT [MAXM]
Each instance: a random induced linear forest F of Q8 is grown, thinned, and split into
A = F cap lower half and B0 = upper part; M = B0 plus random extra upper vertices
(|M| <= MAXM). K, E0, Cmax are the values of F shifted by small random amounts, so both
SAT and UNSAT instances occur. Output lines: hexA hexM K E0 Cmax.
"""
import random
import sys


def nbrs(v, n=8):
    return [v ^ (1 << k) for k in range(n)]


def is_lf(S):
    deg = {}
    for v in S:
        d = sum(1 for u in nbrs(v) if u in S)
        if d > 2:
            return False
        deg[v] = d
    e = sum(deg.values()) // 2
    return len(S) - e == comps(S)


def comps(S):
    seen, c = set(), 0
    for v in S:
        if v in seen:
            continue
        c += 1
        st = [v]
        seen.add(v)
        while st:
            x = st.pop()
            for y in nbrs(x):
                if y in S and y not in seen:
                    seen.add(y)
                    st.append(y)
    return c


def edges(S):
    return sum(1 for v in S for u in nbrs(v) if u in S and u > v)


def can_add(S, u):
    """S stays an induced linear forest after adding u"""
    nb = [w for w in nbrs(u) if w in S]
    if len(nb) > 2:
        return False
    for w in nb:
        if sum(1 for x in nbrs(w) if x in S) >= 2:
            return False
    if len(nb) == 2:  # the two neighbours must lie in different components
        seen, st = {nb[0]}, [nb[0]]
        while st:
            x = st.pop()
            for y in nbrs(x):
                if y in S and y not in seen:
                    if y == nb[1]:
                        return False
                    seen.add(y)
                    st.append(y)
    return True


def grow(rng, target):
    """grow an induced linear forest by random path extensions and random new starts"""
    S = set()
    tries = 0
    while len(S) < target and tries < 3000:
        tries += 1
        ends = [v for v in S if sum(1 for u in nbrs(v) if u in S) <= 1]
        if ends and rng.random() < 0.85:
            v = rng.choice(ends)
            cand = [u for u in nbrs(v) if u not in S]
        else:
            cand = [rng.randrange(256)]
        if not cand:
            continue
        u = rng.choice(cand)
        if u not in S and can_add(S, u):
            S.add(u)
    assert is_lf(S)
    return S


def hexset(S):
    H = sum(1 << (v - 64) for v in S if v >= 64)
    L = sum(1 << v for v in S if v < 64)
    return "%016x%016x" % (H, L)


def main():
    seed, count = int(sys.argv[1]), int(sys.argv[2])
    maxm = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    rng = random.Random(seed)
    out = 0
    while out < count:
        F = grow(rng, rng.randrange(40, 110))
        up = [v - 128 for v in F if v >= 128]
        lo = [v for v in F if v < 128]
        nb = rng.randrange(4, 14)
        if len(up) < nb:
            continue
        B0 = set(rng.sample(up, nb))
        A = set(lo)
        if rng.random() < 0.5 and len(A) > 10:
            A = set(rng.sample(lo, rng.randrange(len(lo) // 2, len(lo) + 1)))
        Fp = A | {b + 128 for b in B0}
        K, E0 = comps(Fp), edges(Fp)
        X = len(A & B0)
        extra = [v for v in range(128) if v not in B0]
        M = set(B0) | set(rng.sample(extra, rng.randrange(0, maxm - len(B0) + 1)))
        dK = rng.choice([0, 0, 0, 1, -1])
        dE = rng.choice([0, 0, 0, 1, -1, 2, -2])
        Cm = max(0, X + rng.choice([0, 0, -1, 1, 5]))
        print(hexset(A), hexset(M), K + dK, E0 + dE, Cm)
        out += 1


main()

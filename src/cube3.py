#!/usr/bin/env python3
"""Split a model-v3 instance (cell_bound3.py) into sub-cases by exact half counts.

A pit F in Q_n with k components and E >= E0 edges, after v2's sorting (c_0 smallest), satisfies (see cell_bound3.py):
  E = eA + eB + c0,  kA = vA - eA >= 1 or vA = 0,  kB = vB - eB,  k = kA + kB - c0,  c0 <= 2 kA,  c0 <= 2 kB,
  eA <= U(kA), eB <= U(kB) with U(j) an upper bound on L(n-1, j),  vA, vB <= 2^(n-2) (forest bound in a half),
  n * c0 <= E <= 2^(n-1) - k.
Every tuple (E, c0, kA, eA) allowed by these is one sub-case (assumptions c0, eA, vA = eA + kA, eB = E - c0 - eA,
vB = eB + kB on exact unary counters). Tuples violating them cannot occur, so the list covers every pit.
U for n-1 = 6: the exact Q6 row (paper, exhaustive). For n-1 = 7: L(7,1..8) = 50,50,50,52,51,50,49,48 (paper Table 3),
and for j >= 9 the safe bound min(Lambda(7), 2^6 - j) = min(52, 64 - j), unless --q7tail48 (L(7,9..16) <= 48).
Optional --depth D: a look-ahead vertex tree inside each sub-case, as in cube2.py.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

Q6 = [26, 26, 25, 24, 24, 24, 24, 24, 22, 20, 20, 20, 18, 16, 16, 16, 14, 12, 10, 8, 8, 6, 4, 4, 2, 2, 2, 0, 0, 0, 0, 0]   # L(6, k), k = 1..32 (exact)
Q5 = [13, 12, 12, 12, 10, 10, 8, 8, 6, 4, 2, 2, 0, 0, 0, 0]   # L(5, k), k = 1..16 (exact)
Q7HEAD = [50, 50, 50, 52, 51, 50, 49, 48]                  # L(7, k), k = 1..8 (exact)


def U(d, j, q7tail48=False):
    if j < 1:
        return None
    if d == 5:
        return Q5[j - 1] if j <= 16 else None
    if d == 6:
        return Q6[j - 1] if j <= 32 else None
    if d == 7:
        if j <= 8:
            return Q7HEAD[j - 1]
        if q7tail48 and j <= 16:
            return 48
        return min(52, 64 - j) if j <= 64 else None
    raise ValueError(d)


def tuples(n, k, E0, q7tail48=False):
    H, half = 1 << (n - 1), 1 << (n - 2)
    out = []
    for E in range(E0, H - k + 1):
        for c0 in range(0, E // n + 1):
            for kA in range(0, k + c0 + 1):
                kB = k + c0 - kA
                if kB < 0 or c0 > 2 * kA or c0 > 2 * kB:
                    continue
                for eA in range(0, E - c0 + 1):
                    eB = E - c0 - eA
                    if kA == 0 and eA > 0 or kB == 0 and eB > 0:
                        continue
                    uA, uB = U(n - 1, kA, q7tail48), U(n - 1, kB, q7tail48)
                    if kA > 0 and (uA is None or eA > uA) or kB > 0 and (uB is None or eB > uB):
                        continue
                    if eA + kA > half or eB + kB > half:
                        continue
                    out.append((E, c0, kA, eA, eB, kB))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--q7tail48", action="store_true")
    ap.add_argument("--exactE", action="store_true",
                    help="only tuples with E = E0 (lemma: deleting an end vertex keeps k and lowers E by one; see cubecheck3.py)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    ts = tuples(a.n, a.k, a.E, a.q7tail48)
    if a.exactE:
        ts = [t for t in ts if t[0] == a.E]
    with open(a.out, "w") as f:
        for E, c0, kA, eA, eB, kB in ts:
            f.write(json.dumps({"n": a.n, "k": a.k, "E": a.E, "id": "n%dk%02d.E%d.c%d.kA%d.eA%d" % (a.n, a.k, E, c0, kA, eA),
                                "Ef": E, "c0": c0, "eA": eA, "vA": eA + kA, "eB": eB, "vB": eB + kB,
                                "cube": [], "status": "open"}) + "\n")
    print("v3 split n=%d k=%d E>=%d q7tail48=%s: %d sub-cases in %.1fs" % (a.n, a.k, a.E, a.q7tail48, len(ts),
                                                                         time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

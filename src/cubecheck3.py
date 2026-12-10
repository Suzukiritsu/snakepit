#!/usr/bin/env python3
"""Coverage check for a cube3.py file, written separately from cube3.tuples (different loop order, own bounds table).

For a snakepit with k components and E >= E0 edges in Q_n, sorted so that c_0 is the smallest direction count:
it lists every integer tuple (E, c0, vA, eA, vB, eB) with
  E0 <= E <= 2^(n-1) - k, n*c0 <= E, eA + eB + c0 = E, (vA - eA) + (vB - eB) - c0 = k,
  0 <= vA, vB <= 2^(n-2), kA = vA - eA >= 0, kB = vB - eB >= 0, (kA = 0 => eA = 0), (kB = 0 => eB = 0),
  c0 <= 2 kA, c0 <= 2 kB, eA <= L(n-1, kA) and eB <= L(n-1, kB) when kA, kB >= 1,
and compares that set with the (Ef, c0, vA, eA, vB, eB) of the file's rows (as a set; duplicates are an error).

  cubecheck3.py FILE.jsonl [--q7tail48] [--exactE]

--exactE: the file must list exactly the tuples with E = E0 (not E >= E0). Lemma (Zefan's approval, 10 Dec 2026; idea
from the parent agent): if a snakepit with k components and E >= E0 + 1 edges exists, deleting an end vertex of a
path component with at least one edge gives an induced linear forest with E - 1 edges and still k components (a
one-edge path leaves an isolated vertex), so a pit with exactly E0 edges exists; the reduction acts on pits before
any symmetry breaking, so the canonical image of that pit lies in an E = E0 sub-case.
"""
import json
import sys

LROW = {  # upper bounds on L(d, j), j = 1.. ; d = 5, 6 exact rows; d = 7: exact for j <= 8, then min(52, 64 - j)
    5: [13, 12, 12, 12, 10, 10, 8, 8, 6, 4, 2, 2, 0, 0, 0, 0],
    6: [26, 26, 25, 24, 24, 24, 24, 24, 22, 20, 20, 20, 18, 16, 16, 16, 14, 12, 10, 8, 8, 6, 4, 4, 2, 2, 2, 0, 0, 0, 0, 0],
}
LROW[7] = [50, 50, 50, 52, 51, 50, 49, 48] + [min(52, 64 - j) for j in range(9, 65)]


def main():
    path = sys.argv[1]
    tail48 = "--q7tail48" in sys.argv
    exactE = "--exactE" in sys.argv
    rows = [json.loads(l) for l in open(path)]
    n, k, E0 = rows[0]["n"], rows[0]["k"], rows[0]["E"]
    assert all((r["n"], r["k"], r["E"]) == (n, k, E0) for r in rows), "mixed instances"
    row = list(LROW[n - 1])
    if tail48 and n == 8:
        row = row[:8] + [48] * 8 + row[16:]
    lim = lambda j: row[j - 1] if 1 <= j <= len(row) else -1
    half = 1 << (n - 2)
    want = set()
    for vA in range(half + 1):
        for vB in range(half + 1):
            for eA in range(vA + 1):
                for eB in range(vB + 1):
                    kA, kB = vA - eA, vB - eB
                    if (kA == 0 and eA > 0) or (kB == 0 and eB > 0):
                        continue
                    if (kA >= 1 and eA > lim(kA)) or (kB >= 1 and eB > lim(kB)):
                        continue
                    c0 = kA + kB - k
                    if c0 < 0 or c0 > 2 * kA or c0 > 2 * kB:
                        continue
                    E = eA + eB + c0
                    if E < E0 or E > (1 << (n - 1)) - k or n * c0 > E:
                        continue
                    if exactE and E != E0:
                        continue
                    want.add((E, c0, vA, eA, vB, eB))
    got = [(r["Ef"], r["c0"], r["vA"], r["eA"], r["vB"], r["eB"]) for r in rows]
    ok = len(got) == len(set(got)) and set(got) == want
    print("%s: n=%d k=%d E>=%d: file %d tuples, independent enumeration %d, missing %d, extra %d -> %s" %
          (path, n, k, E0, len(got), len(want), len(want - set(got)), len(set(got) - want), "OK" if ok else "MISMATCH"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

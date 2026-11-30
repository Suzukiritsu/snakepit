#!/usr/bin/env python3
"""Split a model-v2 instance (cell_bound2.py) into sub-cases.

Level 1 (global, the paper's split along the least-used coordinate): c_0 = t for t = 0..T and one case c_0 >= T+1,
where T = floor((2^(n-1) - k) / n) (since n*c_0 <= E <= 2^(n-1) - k, the last case is infeasible, but it is still
listed and solved); for each t, e(A) = a for a = 0..Lambda(n-1) and one case e(A) >= Lambda(n-1)+1.
Level 2 (optional, --depth D > 0): inside each level-1 case, a look-ahead tree on vertices as in cube.py.
A leaf that unit propagation already refutes is marked "refuted"; the others are "open" (solved by conquer2.py).

Output JSONL: {"n","k","E","id","t","a","cube": [[v, 0|1], ...], "status"}, where t / a are an int or "geN".
Coverage: level 1 lists every integer value of (c_0, e(A)); level 2 trees are checked by cubecheck2.py.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import cell_bound2  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def count_assumptions(unary_out, val):
    """Assumptions for 'count == val' (int) or 'count >= N' ('geN') on an exact unary counter."""
    if isinstance(val, str):
        t = int(val[2:])
        return [unary_out[t - 1]] if t - 1 < len(unary_out) else None  # None: impossible (more than all inputs)
    lits = []
    if val >= 1:
        lits.append(unary_out[val - 1])
    if val < len(unary_out):
        lits.append(-unary_out[val])
    return lits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--depth", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    n, H = a.n, 1 << (a.n - 1)
    m = cell_bound2.build(n, a.k, a.E)
    x = m["x"]
    s = Solver(name="minisat22", bootstrap_with=m["cls"])
    T = (H - a.k) // n
    LA = cell_bound2.LAMBDA[n - 1]
    groups = []
    for t in list(range(T + 1)) + ["ge%d" % (T + 1)]:
        if isinstance(t, str):
            groups.append((t, None))
            continue
        for av in list(range(LA + 1)) + ["ge%d" % (LA + 1)]:
            groups.append((t, av))
    leaves = []
    t0 = time.time()
    for t, av in groups:
        base = count_assumptions(m["c0"], t)
        if av is not None:
            b2 = count_assumptions(m["eA"], av)
            base = None if base is None or b2 is None else base + b2
        gid = "n%dk%02d.t%s.a%s" % (n, a.k, t, av)
        if base is None:
            leaves.append((gid, t, av, [], "refuted"))
            continue
        lits = lambda cube: base + [x[v] if b else -x[v] for v, b in cube]

        def rec(cube, depth, path):
            ok, imp = s.propagate(assumptions=lits(cube))
            if not ok:
                leaves.append((gid + "." + (path or "r"), t, av, cube, "refuted"))
                return
            if depth == a.depth:
                leaves.append((gid + "." + (path or "r"), t, av, cube, "open"))
                return
            nimp = len(imp)
            fixed = {abs(l) for l in imp} | {abs(l) for l in lits(cube)}
            best, bscore = None, -1
            for v in range(1 << n):
                if x[v] in fixed:
                    continue
                okp, ip = s.propagate(assumptions=lits(cube + [(v, 1)]))
                okn, inn = s.propagate(assumptions=lits(cube + [(v, 0)]))
                if not okp and not okn:
                    leaves.append((gid + "." + (path or "r"), t, av, cube, "refuted"))
                    return
                if not okp or not okn:
                    bad, good = ((v, 1), (v, 0)) if not okp else ((v, 0), (v, 1))
                    leaves.append((gid + "." + path + "!%s%d" % ("+-"[1 - bad[1]], bad[0]), t, av, cube + [bad],
                                   "refuted"))
                    rec(cube + [good], depth, path + "!%s%d" % ("+-"[1 - good[1]], good[0]))
                    return
                sc = (len(ip) - nimp + 1) * (len(inn) - nimp + 1)
                if sc > bscore:
                    best, bscore = v, sc
            if best is None:
                leaves.append((gid + "." + (path or "r"), t, av, cube, "open"))
                return
            rec(cube + [(best, 1)], depth + 1, path + "+%d" % best)
            rec(cube + [(best, 0)], depth + 1, path + "-%d" % best)

        rec([], 0, "")
    with open(a.out, "w") as f:
        for gid, t, av, cube, st in leaves:
            f.write(json.dumps({"n": n, "k": a.k, "E": a.E, "id": gid, "t": t, "a": av,
                                "cube": [[v, b] for v, b in cube], "status": st}) + "\n")
    print("v2 split n=%d k=%d E=%d depth=%d: %d groups, %d leaves (%d open, %d refuted) in %.1fs" %
          (n, a.k, a.E, a.depth, len(groups), len(leaves), sum(1 for l in leaves if l[4] == "open"),
           sum(1 for l in leaves if l[4] == "refuted"), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

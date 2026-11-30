#!/usr/bin/env python3
"""Split one cell_bound instance ("Q_n, exactly k components, >= E edges") into sub-cases (cubes) by look-ahead.

A cube fixes some vertices in or out of the pit. The cubes are the leaves of a binary tree: at each node one vertex v is
chosen and the node splits into "v in" and "v out", so the leaves cover every pit exactly once. A leaf whose fixed
vertices already contradict the formula under unit propagation is marked "refuted" (propagation is implied by the
formula, so that sub-case has no solution); every other leaf is "open" and is solved by conquer.py.
Look-ahead (as in march-style cubers): at a node, for each free vertex v propagate "v in" and "v out"; if one side
fails, the other is forced (the failed side is recorded as a refuted leaf); otherwise score (a+1)(b+1), where a, b are
the numbers of newly implied literals, and branch on the best v.

Output JSONL, one line per leaf: {"n","k","E","id","cube": [[v, 0|1], ...], "status": "open"|"refuted"}.
With --prefix FILE --id ID the split starts from that leaf's cube (used to re-split sub-cases that time out).
Check of the cover: the leaves of one tree are pairwise disjoint and their measures 2^-|cube| sum to 1 (cubecheck.py).
"""
import argparse
import json
import sys
import time

sys.path.insert(0, __import__("os").path.dirname(__file__))
import cell_bound  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--depth", type=int, required=True, help="number of branching decisions per leaf")
    ap.add_argument("--prefix", default=None, help="cube file holding the leaf to start from")
    ap.add_argument("--id", default=None, help="id of that leaf")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    n = a.n
    x, cls = cell_bound.build(n, a.k, a.E)
    var2v = {x[v]: v for v in range(1 << n)}
    s = Solver(name="minisat22", bootstrap_with=cls)
    root = []
    rid = "n%dk%02d" % (n, a.k)
    if a.prefix:
        for line in open(a.prefix):
            r = json.loads(line)
            if r["id"] == a.id:
                root = [(v, b) for v, b in r["cube"]]
        assert root, "prefix cube not found"
        rid = a.id
    lits = lambda cube: [x[v] if b else -x[v] for v, b in cube]
    leaves = []
    t0 = time.time()

    def rec(cube, depth, path):
        ok, imp = s.propagate(assumptions=lits(cube))
        if not ok:
            leaves.append((path, cube, "refuted"))
            return
        if depth == a.depth:
            leaves.append((path, cube, "open"))
            return
        base = len(imp)
        fixed = {abs(l) for l in imp} | {abs(l) for l in lits(cube)}
        best, bscore = None, -1
        for v in range(1 << n):
            if x[v] in fixed:
                continue
            okp, ip = s.propagate(assumptions=lits(cube + [(v, 1)]))
            okn, inn = s.propagate(assumptions=lits(cube + [(v, 0)]))
            if not okp and not okn:
                leaves.append((path, cube, "refuted"))
                return
            if not okp or not okn:   # failed literal: record the failed side, continue on the other (same depth)
                bad, good = ((v, 1), (v, 0)) if not okp else ((v, 0), (v, 1))
                leaves.append((path + "!%s%d" % ("+-"[1 - bad[1]], bad[0]), cube + [bad], "refuted"))
                rec(cube + [good], depth, path + "!%s%d" % ("+-"[1 - good[1]], good[0]))
                return
            sc = (len(ip) - base + 1) * (len(inn) - base + 1)
            if sc > bscore:
                best, bscore = v, sc
        if best is None:              # every vertex fixed: a full assignment that propagation accepts
            leaves.append((path, cube, "open"))
            return
        rec(cube + [(best, 1)], depth + 1, path + "+%d" % best)
        rec(cube + [(best, 0)], depth + 1, path + "-%d" % best)

    rec(root, 0, "")
    with open(a.out, "w") as f:
        for i, (path, cube, st) in enumerate(leaves):
            f.write(json.dumps({"n": n, "k": a.k, "E": a.E, "id": "%s.%s" % (rid, path or "r"),
                                "cube": [[v, b] for v, b in cube], "status": st}) + "\n")
    print("n=%d k=%d E=%d depth=%d: %d leaves (%d open, %d refuted) in %.1fs" %
          (n, a.k, a.E, a.depth, len(leaves), sum(1 for l in leaves if l[2] == "open"),
           sum(1 for l in leaves if l[2] == "refuted"), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

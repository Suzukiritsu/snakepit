#!/usr/bin/env python3
"""Look-ahead split of one model-v3 sub-case into pieces (cube-and-conquer), as cube2.py does for model v2.

Inside the sub-case (its exact counts as unit assumptions), build a binary tree on vertex variables x[v] down to
depth D. At each node, pick the unfixed vertex whose two branches together propagate most (product score, as in
cube2.py). A branch that fails unit propagation is a refuted leaf; a vertex with exactly one failing branch is fixed
to the other value without using depth. Leaves at depth D are the open pieces. Every assignment of the sub-case lies
in exactly one leaf, so the open pieces together with the refuted leaves cover the sub-case.

The input row may itself be a piece (a row with a "cube"): the tree then starts from that cube, so the new pieces
cover the piece and their cubes extend it (recursive splitting of a piece that runs long).

  cube3_la.py CUBES.jsonl --id ID --depth D --out PIECES.jsonl
Each output line is the parent sub-case with "id" = parent id + "." + path, "cube" = [[vertex, 0/1], ...],
"parent" = parent id and "status" = open | refuted; bench4.py adds "cube" to the sub-case's units.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import cell_bound4                       # noqa: E402
from pysat.solvers import Solver         # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cubes")
    ap.add_argument("--id", required=True)
    ap.add_argument("--depth", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    r = next(json.loads(l) for l in open(a.cubes) if json.loads(l)["id"] == a.id)
    n, k, E = r["n"], r["k"], r["E"]
    t0 = time.time()
    m = cell_bound4.build(n, k, E, lex=True)
    base = cell_bound4.subcase_units(m, dict(r, cube=[]), parity=False)
    x = m["x"]
    s = Solver(name="minisat22", bootstrap_with=m["cls"])
    build_s = time.time() - t0
    leaves = []

    def lits(cube):
        return base + [x[v] if b else -x[v] for v, b in cube]

    def rec(cube, depth, path):
        ok, imp = s.propagate(assumptions=lits(cube))
        if not ok:
            leaves.append((path or "r", cube, "refuted"))
            return
        if depth == a.depth:
            leaves.append((path or "r", cube, "open"))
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
                leaves.append((path or "r", cube, "refuted"))
                return
            if not okp or not okn:
                bad, good = ((v, 1), (v, 0)) if not okp else ((v, 0), (v, 1))
                leaves.append((path + "!%s%d" % ("+-"[1 - bad[1]], bad[0]), cube + [bad], "refuted"))
                rec(cube + [good], depth, path + "!%s%d" % ("+-"[1 - good[1]], good[0]))
                return
            sc = (len(ip) - nimp + 1) * (len(inn) - nimp + 1)
            if sc > bscore:
                best, bscore = v, sc
        if best is None:
            leaves.append((path or "r", cube, "open"))
            return
        rec(cube + [(best, 1)], depth + 1, path + "+%d" % best)
        rec(cube + [(best, 0)], depth + 1, path + "-%d" % best)

    rec([(v, b) for v, b in r.get("cube", [])], 0, "")
    with open(a.out, "w") as f:
        for path, cube, st in leaves:
            q = dict(r, id=r["id"] + "." + path, cube=[[v, b] for v, b in cube], status=st, parent=r["id"])
            f.write(json.dumps(q) + "\n")
    print("look-ahead %s depth %d: build %.1fs, %d leaves (%d open, %d refuted), split time %.1fs" % (
        a.id, a.depth, build_s, len(leaves), sum(1 for l in leaves if l[2] == "open"),
        sum(1 for l in leaves if l[2] == "refuted"), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

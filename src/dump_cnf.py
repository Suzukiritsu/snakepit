#!/usr/bin/env python3
"""Write one sub-case of a cube3.py file as a stand-alone DIMACS CNF, for proof-producing solvers.

The CNF is the model v3 encoding of "a snakepit in Q_n with exactly k components and at least E edges"
(cell_bound3.build) without the lex-leader symmetry constraints, plus the sub-case's fixed counts
(c0, eA, vA, eB, vB) and cube literals as unit clauses: the same problem the CaDiCaL re-check solved
under assumptions. An UNSAT certificate for this CNF therefore needs no symmetry argument.

  dump_cnf.py CUBES --index I --out FILE.cnf      (I = 0-based line number in CUBES)
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import cell_bound3  # noqa: E402
from cube2 import count_assumptions  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cubes")
    ap.add_argument("--index", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.cubes)]
    r = rows[a.index]
    m = cell_bound3.build(r["n"], r["k"], r["E"], lex=False)
    x = m["x"]
    units = []
    for key in ("c0", "eA", "vA", "eB", "vB"):
        units += count_assumptions(m[key], r[key])
    units += [x[v] if b else -x[v] for v, b in r["cube"]]
    cls = [list(c) for c in m["cls"]] + [[u] for u in units]
    nv = max(abs(l) for c in cls for l in c)
    with open(a.out, "w") as f:
        f.write("c %s\n" % r["id"])
        f.write("p cnf %d %d\n" % (nv, len(cls)))
        for c in cls:
            f.write(" ".join(map(str, c)) + " 0\n")
    print(json.dumps({"id": r["id"], "vars": nv, "clauses": len(cls)}))


if __name__ == "__main__":
    main()

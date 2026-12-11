#!/usr/bin/env python3
"""Propagation features of every sub-case and piece named in the run lists (for analysis/train/runs.jsonl).

For each (n, k, E) the v3 model is built once; each row's units (its counts and its cube) are then propagated with
MiniSat's unit propagation, and the number of vertex variables fixed to 1, fixed to 0 and left free is recorded,
with the total number of implied literals. Rows already in the output are skipped, so the script can be re-run as
new lists appear. Usage (from ~/snakepit): venv/bin/python analysis/train/features.py TASKFILE... > log
"""
import glob
import json
import os
import sys

sys.path.insert(0, "srcx")

import cell_bound4                      # noqa: E402
from pysat.solvers import Solver        # noqa: E402

OUT = "analysis/train/features.jsonl"


def task_lines(files):
    for f in files:
        for line in open(f):
            p = line.split()
            if len(p) >= 7 and p[0].endswith(".jsonl") and p[6].endswith(".jsonl"):
                yield p


def main():
    files = sys.argv[1:] or sorted(glob.glob("*.txt"))
    done = set()
    if os.path.exists(OUT):
        done = {json.loads(l)["id"] for l in open(OUT)}
    want = {}
    rows_cache = {}
    for p in task_lines(files):
        cf, rid = p[0], p[1]
        if rid in done or not os.path.exists(cf):
            continue
        if cf not in rows_cache:
            rows_cache[cf] = {json.loads(l)["id"]: json.loads(l) for l in open(cf)}
        r = rows_cache[cf].get(rid)
        if r is not None:
            want.setdefault((r["n"], r["k"], r["E"]), {})[rid] = r
    with open(OUT, "a") as out:
        for (n, k, E), rows in sorted(want.items()):
            try:
                m = cell_bound4.build(n, k, E, lex=True)
            except Exception as ex:          # e.g. n = 9 needs a bound table this model may lack
                print("skip", n, k, E, ex, flush=True)
                continue
            x = m["x"]
            xs = {x[v]: v for v in range(1 << n)}
            with Solver(name="minisat22", bootstrap_with=m["cls"]) as s:
                for rid, r in rows.items():
                    u = cell_bound4.subcase_units(m, dict(r, cube=r.get("cube", [])), parity=False)
                    ok, imp = s.propagate(assumptions=u)
                    lits = set(imp) | set(u)
                    f1 = sum(1 for l in lits if l > 0 and l in xs)
                    f0 = sum(1 for l in lits if l < 0 and -l in xs)
                    out.write(json.dumps({"id": rid, "prop_ok": ok, "fixed1": f1, "fixed0": f0,
                                          "free": (1 << n) - f1 - f0, "implied": len(imp),
                                          "vars": m["pool"].top}) + "\n")
            out.flush()
            print("done", n, k, E, len(rows), flush=True)


if __name__ == "__main__":
    main()

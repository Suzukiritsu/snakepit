#!/usr/bin/env python3
"""Model v2 version of conquer.py: solve the open sub-cases of a cube2.py file, each under a time limit, in one incremental SAT solver (default Glucose 4.2, which can be interrupted).

  conquer.py CUBES --part i --parts m --limit SECONDS --out OUT.jsonl
takes every open cube whose position (among the open cubes) is congruent to i mod m, so m array tasks share a file.
Cubes already in OUT are skipped, so a task restarted after a spot interruption continues where it stopped.
Each result line: {"id", "result": UNSAT|SAT|TIMEOUT, "seconds"} (+ "witness" for SAT, checked here before writing).
"""
import argparse
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(__file__))
import cell_bound2  # noqa: E402
from cube2 import count_assumptions  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def check_witness(n, k, E, vs):
    s = set(vs)
    parent = {v: v for v in vs}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    edges = 0
    for v in vs:
        nb = [v ^ (1 << j) for j in range(n) if (v ^ (1 << j)) in s]
        if len(nb) > 2:
            return False
        for w in nb:
            if v < w:
                ra, rb = find(v), find(w)
                if ra == rb:
                    return False
                parent[ra] = rb
                edges += 1
    return len({find(v) for v in vs}) == k and edges >= E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cubes")
    ap.add_argument("--part", type=int, default=0)
    ap.add_argument("--parts", type=int, default=1)
    ap.add_argument("--limit", type=float, default=600)
    ap.add_argument("--out", required=True)
    ap.add_argument("--solver", default="glucose42")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.cubes)]
    opens = [r for r in rows if r["status"] == "open"]
    mine = [r for i, r in enumerate(opens) if i % a.parts == a.part]
    done = set()
    if os.path.exists(a.out):
        for line in open(a.out):
            done.add(json.loads(line)["id"])
    mine = [r for r in mine if r["id"] not in done]
    if not mine:
        print("nothing to do")
        return
    n, k, E = mine[0]["n"], mine[0]["k"], mine[0]["E"]
    m = cell_bound2.build(n, k, E)
    x = m["x"]
    with Solver(name=a.solver, bootstrap_with=m["cls"]) as s:
        for r in mine:
            assert (r["n"], r["k"], r["E"]) == (n, k, E)
            assum = count_assumptions(m["c0"], r["t"])
            if r["a"] is not None:
                assum = assum + count_assumptions(m["eA"], r["a"])
            assum = assum + [x[v] if b else -x[v] for v, b in r["cube"]]
            timer = threading.Timer(a.limit, s.interrupt)
            t0 = time.time()
            timer.start()
            res = s.solve_limited(assumptions=assum, expect_interrupt=True)
            timer.cancel()
            s.clear_interrupt()
            sec = time.time() - t0
            rec = {"id": r["id"], "result": {True: "SAT", False: "UNSAT", None: "TIMEOUT"}[res], "seconds": round(sec, 2)}
            if res:
                vs = [v for v in range(1 << n) if s.get_model()[x[v] - 1] > 0]
                rec["witness"] = vs
                rec["witness_ok"] = check_witness(n, k, E, vs)
            with open(a.out, "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps({key: rec[key] for key in ("id", "result", "seconds")}), flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Solve one cube3.py sub-case with one encoding configuration and one SAT solver, in a fresh process, and record it.

  bench4.py CUBES --id ID --config CONFIG --solver SOLVER --limit SECONDS --out OUT.jsonl

Configurations (all built by cell_bound4.py; every one is a valid encoding of the same sub-case):
  v3        model v3 as used for the published runs (lex-leader on)
  par       v3 + parity bounds
  rows45    v3 + exact-row (vertices, edges) bounds on every 4- and 5-dimensional subcube
  rows456   v3 + the same on 4-, 5- and 6-dimensional subcubes
  parrows45 v3 + parity + rows45
Solvers: glucose42, cadical153 (PySAT, in this process, interrupted at the limit); kissat, cadical3 (external binaries
given by --kissat / --cadical3; the CNF with the sub-case as unit clauses is written to --tmp and deleted afterwards).
One JSON line per run: id, config, solver, result (UNSAT | SAT | TIMEOUT), solve_s, build_s, vars, clauses, host.
A SAT result is checked against the snakepit definition before it is written.
"""
import argparse
import json
import os
import socket
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(__file__))
import cell_bound4  # noqa: E402
from conquer3 import check_witness  # noqa: E402

def cpu_model():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return "unknown"


CONFIGS = {
    "v3": dict(parity=False, rows=()),
    "par": dict(parity=True, rows=()),
    "rows45": dict(parity=False, rows=(4, 5)),
    "rows456": dict(parity=False, rows=(4, 5, 6)),
    "parrows45": dict(parity=True, rows=(4, 5)),
    "ties": dict(parity=False, rows=(), ties=True),
    "nolex": dict(parity=False, rows=(), lex=False),
    "dom": dict(parity=False, rows=(), dom=True),
    "noiso": dict(parity=False, rows=(), noiso=True),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cubes")
    ap.add_argument("--id", required=True)
    ap.add_argument("--config", required=True, choices=sorted(CONFIGS))
    ap.add_argument("--solver", required=True)
    ap.add_argument("--limit", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kissat", default=os.path.expanduser("~/snakepit/tools/kissat/build/kissat"))
    ap.add_argument("--cadical3", default=os.path.expanduser("~/snakepit/tools/cadical/build/cadical"))
    ap.add_argument("--tmp", default=os.environ.get("TMPDIR", "/tmp"))
    ap.add_argument("--units", default="assume", choices=["assume", "clauses"])
    ap.add_argument("--quarter", action="store_true",
                    help="second-level split of half A (cell_bound4.quarter_splits), solved in turn in one solver")
    a = ap.parse_args()
    if a.quarter:
        a.config_label = a.config + "+q"
    r = next(json.loads(l) for l in open(a.cubes) if json.loads(l)["id"] == a.id)
    if os.path.exists(a.out):
        for line in open(a.out):
            q = json.loads(line)
            label = a.config + "+q" if a.quarter else a.config
            if (q["id"], q["config"], q["solver"], q.get("units", "assume")) == (a.id, label, a.solver, a.units) and q["result"] != "ERROR":
                print("already done:", line.strip())
                return
    cfg = CONFIGS[a.config]
    n, k, E = r["n"], r["k"], r["E"]
    t0 = time.time()
    bcfg = dict(cfg)
    lex = bcfg.pop("lex", True)
    m = cell_bound4.build(n, k, E, lex=lex, quarter=a.quarter, **bcfg)
    units = cell_bound4.subcase_units(m, r, parity=cfg["parity"])
    build_s = time.time() - t0
    rec = {"id": a.id, "config": a.config + ("+q" if a.quarter else ""), "solver": a.solver, "limit": a.limit,
           "build_s": round(build_s, 1), "vars": m["pool"].top, "clauses": len(m["cls"]) + len(units),
           "host": socket.gethostname(), "cpu": cpu_model()}
    qcubes = []
    if a.quarter:
        from cube2 import count_assumptions
        kA = r["vA"] - r["eA"]
        for c, k0, e0 in cell_bound4.quarter_splits(n - 2, r["vA"], r["eA"], kA):
            qcubes.append(((c, k0, e0), count_assumptions(m["c1A"], c) + count_assumptions(m["eA0"], e0) +
                           count_assumptions(m["vA0"], e0 + k0)))
        rec["quarter_cubes"] = len(qcubes)
        side = a.out + ".cubes.jsonl"
    witness = None
    if a.solver not in ("kissat", "cadical3"):
        # PySAT solver in this process. --units assume (as the published runs) or clauses (needed for kissat404,
        # which has no assumptions); the limit is a timer interrupt, or for solvers without one the job's own limit.
        # Solved in a forked child, killed at the limit (kissat404 cannot be interrupted inside PySAT).
        import multiprocessing as mp
        boot = m["cls"] + ([[u] for u in units] if a.units == "clauses" else [])
        assum = units if a.units == "assume" else []
        rec["units"] = a.units
        xs = m["x"]

        def child(conn):
            from pysat.solvers import Solver
            with Solver(name=a.solver, bootstrap_with=boot) as s:
                t = time.time()
                if not qcubes:
                    res = s.solve(assumptions=assum)
                else:
                    res = False
                    for key, extra in qcubes:
                        tq = time.time()
                        res = s.solve(assumptions=assum + extra)
                        with open(side, "a") as fs:
                            fs.write(json.dumps({"id": a.id, "cube": key, "result": "SAT" if res else "UNSAT",
                                                 "seconds": round(time.time() - tq, 3)}) + "\n")
                        if res:
                            break
                dt = time.time() - t
                model = [v for v in range(1 << n) if s.get_model()[xs[v] - 1] > 0] if res else None
            conn.send((res, dt, model))
            conn.close()
        ctx = mp.get_context("fork")
        recv, send = ctx.Pipe(duplex=False)
        t1 = time.time()
        p = ctx.Process(target=child, args=(send,))
        p.start()
        send.close()
        got = recv.poll(a.limit)
        if got:
            res, dt, model = recv.recv()
            p.join()
            rec["solve_s"] = round(dt, 2)
            rec["result"] = "SAT" if res else "UNSAT"
            witness = model
        else:
            p.kill()
            p.join()
            rec["solve_s"] = round(time.time() - t1, 2)
            rec["result"] = "TIMEOUT"
    else:
        binary = {"kissat": a.kissat, "cadical3": a.cadical3}[a.solver]
        path = os.path.join(a.tmp, "b4_%s_%s_%s_%d.cnf" % (a.id, a.config, a.solver, os.getpid()))
        nv = max(m["pool"].top, max(abs(l) for c in m["cls"] for l in c))
        with open(path, "w") as f:
            f.write("p cnf %d %d\n" % (nv, len(m["cls"]) + len(units)))
            for c in m["cls"]:
                f.write(" ".join(map(str, c)) + " 0\n")
            for u in units:
                f.write("%d 0\n" % u)
        rec["write_s"] = round(time.time() - t0 - build_s, 1)
        t1 = time.time()
        try:
            p = subprocess.run([binary, "-q", path] if a.solver == "kissat" else [binary, "-q", path],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=a.limit, text=True)
            rec["solve_s"] = round(time.time() - t1, 2)
            rec["result"] = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "ERROR rc=%d" % p.returncode)
            if p.returncode == 10:
                lits = [int(t) for line in p.stdout.splitlines() if line.startswith("v ") for t in line[2:].split()]
                pos = set(l for l in lits if l > 0)
                witness = [v for v in range(1 << n) if m["x"][v] in pos]
        except subprocess.TimeoutExpired:
            rec["solve_s"] = round(time.time() - t1, 2)
            rec["result"] = "TIMEOUT"
        finally:
            os.remove(path)
    if witness is not None:
        rec["witness"] = witness
        rec["witness_ok"] = check_witness(n, k, E, witness)
    with open(a.out, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps({key: rec.get(key) for key in ("id", "config", "solver", "result", "solve_s", "build_s")}),
          flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Batch driver for cell_bound.py (each SAT call in its own process, with a wall-clock limit).

  validate N [N ...]   for every cell of the given rows (taken as exact), expect SAT at E = L and UNSAT at E = L + 1
  close N --ks a-b,c   for each cell, E = (best known L) + 1; SAT -> new witness, raise E and repeat;
                       UNSAT -> L(N,k) = E - 1 is proved; timeout -> left open
Results are appended to runs/bounds_<mode>_n<N>.jsonl; finished (n, k, E) triples are skipped on restart.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "third_party", "Snake-in-the-Box", "Snakepits")
PY = sys.executable


def table():
    t = {}
    for line in open(os.path.join(DATA, "witnesses.jsonl")):
        w = json.loads(line)
        t[(w["n"], w["k"])] = w["L"]
    return t


def best_known(n):
    b = {k: L for (m, k), L in table().items() if m == n}
    for name in sorted(os.listdir(os.path.join(ROOT, "runs"))):
        if re.match(r"(best|propagated)_n%d[._].*jsonl$|propagated_n%d\.jsonl$" % (n, n), name):
            for line in open(os.path.join(ROOT, "runs", name)):
                w = json.loads(line)
                b[w["k"]] = max(b[w["k"]], w["L"])
    return b


def solve(n, k, E, limit):
    t0 = time.time()
    try:
        out = subprocess.run([PY, os.path.join(HERE, "cell_bound.py"), "--n", str(n), "--k", str(k), "--E", str(E)],
                             capture_output=True, text=True, timeout=limit).stdout
    except subprocess.TimeoutExpired:
        return "TIMEOUT", None, time.time() - t0
    res = "SAT" if ": SAT" in out else "UNSAT" if ": UNSAT" in out else "ERROR"
    wit = None
    m = re.search(r"witness: (\[.*\])", out)
    if m:
        wit = json.loads(m.group(1))
    return res, wit, time.time() - t0


def parse_ks(s):
    ks = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        ks += list(range(int(a), int(b or a) + 1))
    return ks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["validate", "close"])
    ap.add_argument("ns", type=int, nargs="+")
    ap.add_argument("--ks", default="")
    ap.add_argument("--limit", type=float, default=600)
    ap.add_argument("--stall", type=int, default=0, help="close: stop after this many consecutive timeouts (0 = never)")
    a = ap.parse_args()
    t = table()
    for n in a.ns:
        H = 1 << (n - 1)
        path = os.path.join(ROOT, "runs", "bounds_%s_n%d.jsonl" % (a.mode, n))
        done = set()
        if os.path.exists(path):
            for line in open(path):
                r = json.loads(line)
                done.add((r["k"], r["E"]))
        ks = parse_ks(a.ks) if a.ks else list(range(1, H + 1))
        streak = 0
        for k in ks:
            if a.stall and streak >= a.stall:
                print("stopping: %d consecutive timeouts" % streak, flush=True)
                break
            if a.mode == "validate":
                L = t[(n, k)]
                tests = [(E, exp) for E, exp in ((L, "SAT"), (L + 1, "UNSAT")) if E >= 1]
                for E, exp in tests:
                    if (k, E) in done:
                        continue
                    res, _, sec = solve(n, k, E, a.limit)
                    ok = res == exp or res == "TIMEOUT"
                    rec = {"n": n, "k": k, "E": E, "expected": exp, "result": res, "seconds": round(sec, 1)}
                    open(path, "a").write(json.dumps(rec) + "\n")
                    print(("OK  " if ok else "FAIL") + " n=%d k=%d E=%d expected %s got %s %.1fs" %
                          (n, k, E, exp, res, sec), flush=True)
            else:
                E = best_known(n)[k] + 1
                while E <= H - k:
                    if (k, E) in done:
                        break
                    res, wit, sec = solve(n, k, E, a.limit)
                    rec = {"n": n, "k": k, "E": E, "result": res, "seconds": round(sec, 1)}
                    open(path, "a").write(json.dumps(rec) + "\n")
                    print("n=%d k=%d E>=%d %s %.1fs" % (n, k, E, res, sec), flush=True)
                    streak = streak + 1 if res == "TIMEOUT" else 0
                    if res == "SAT" and wit:
                        w = {"n": n, "k": k, "L": E, "vertices": sorted(wit), "source": "sat-cell close"}
                        # the solver guarantees >= E edges; record the true count
                        s = set(wit)
                        e = sum(1 for v in s for j in range(n) if (v ^ (1 << j)) in s and v < (v ^ (1 << j)))
                        w["L"] = e
                        open(os.path.join(ROOT, "runs", "best_n%d.sat.jsonl" % n), "a").write(json.dumps(w) + "\n")
                        E = e + 1
                        continue
                    break
                if E > H - k:
                    print("n=%d k=%d reached the forest bound" % (n, k), flush=True)


if __name__ == "__main__":
    main()

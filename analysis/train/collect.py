#!/usr/bin/env python3
"""Join every solver run with its sub-case into one training record per run (analysis/train/runs.jsonl).

Reads every run list (*.txt task files: CUBES ID CONFIG SOLVER UNITS LIMIT OUT [FLAGS]), the sub-case or piece row
in CUBES, every record bench4.py appended to OUT, and analysis/train/features.jsonl when present. A listed run with
no record yet is written with result null (pending, running, or killed before the end). Also writes
analysis/train/tree_leaves.jsonl (every leaf of every split tree with its piece's runs). Format: analysis/train/README.md. Usage (from ~/snakepit): venv/bin/python analysis/train/collect.py
"""
import glob
import json
import os
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "srcx")

from cube3 import U                     # noqa: E402

OUT = "analysis/train/runs.jsonl"
LEAVES = "analysis/train/tree_leaves.jsonl"


def half_bound(n, j):
    try:
        return U(n - 1, j, q7tail48=True) if j > 0 else 0
    except Exception:
        return None


def main():
    feats = {}
    if os.path.exists("analysis/train/features.jsonl"):
        for l in open("analysis/train/features.jsonl"):
            o = json.loads(l)
            feats[o["id"]] = o
    rows_cache, seen, n_out = {}, set(), 0
    with open(OUT + ".tmp", "w") as out:
        for tf in sorted(glob.glob("*.txt")):
            for line in open(tf):
                p = line.split()
                if not (len(p) >= 7 and p[0].endswith(".jsonl") and p[6].endswith(".jsonl")):
                    continue
                cf, rid, config, solver, units, limit, path = p[:7]
                if path in seen:
                    continue
                seen.add(path)
                if cf not in rows_cache:
                    rows_cache[cf] = ({json.loads(l)["id"]: json.loads(l) for l in open(cf)}
                                      if os.path.exists(cf) else {})
                r = rows_cache[cf].get(rid, {})
                n, k = r.get("n"), r.get("k")
                kA = r["vA"] - r["eA"] if "vA" in r else None
                kB = r["vB"] - r["eB"] if "vB" in r else None
                base = {"id": rid, "parent": r.get("parent"), "n": n, "k": k, "E": r.get("Ef", r.get("E")), "Ebound": r.get("E"),
                        "c0": r.get("c0"), "kA": kA, "eA": r.get("eA"), "vA": r.get("vA"),
                        "kB": kB, "eB": r.get("eB"), "vB": r.get("vB"),
                        "cube": r.get("cube", []), "depth": len(r.get("cube", [])),
                        "list": tf, "flags": p[7:]}
                if n and kA is not None:
                    uA, uB = half_bound(n, kA), half_bound(n, kB)
                    half = 1 << (n - 2)
                    base.update(slackA=None if uA is None else uA - r["eA"],
                                slackB=None if uB is None else uB - r["eB"],
                                roomA=half - r["vA"], roomB=half - r["vB"])
                f = feats.get(rid)
                if f:
                    base.update(fixed1=f["fixed1"], fixed0=f["fixed0"], free=f["free"], implied=f["implied"])
                recs = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
                if not recs:
                    recs = [{"config": config, "solver": solver, "limit": float(limit), "result": None}]
                for q in recs:
                    res = q.get("result")
                    d = dict(base)
                    d.update(config=q.get("config", config), solver=q.get("solver", solver), units=units,
                             limit=q.get("limit", float(limit)), result=res, time_s=q.get("solve_s"),
                             build_s=q.get("build_s"), censored=res == "TIMEOUT", cpu=q.get("cpu"),
                             host=q.get("host"), model_vars=q.get("vars"), model_clauses=q.get("clauses"),
                             source=path)
                    out.write(json.dumps(d) + "\n")
                    n_out += 1
    os.replace(OUT + ".tmp", OUT)
    # Leaves of every recorded split, each with the runs of its piece (joined on the piece id).
    runs = {}
    for l in open(OUT):
        d = json.loads(l)
        if d["result"] is not None:
            runs.setdefault(d["id"], []).append({key: d[key] for key in
                                                 ("config", "solver", "cpu", "limit", "result", "time_s", "censored")})
    n_leaf = 0
    with open(LEAVES + ".tmp", "w") as out:
        for tf in sorted(glob.glob("analysis/train/trees/*.tree.jsonl")):
            for l in open(tf):
                t = json.loads(l)
                if t["kind"] == "leaf":
                    out.write(json.dumps(dict(t, tree=os.path.basename(tf), runs=runs.get(t["piece"], []))) + "\n")
                    n_leaf += 1
    os.replace(LEAVES + ".tmp", LEAVES)
    print("runs", n_out, "lists", len(glob.glob("*.txt")), "features", len(feats), "leaves", n_leaf, flush=True)


if __name__ == "__main__":
    main()

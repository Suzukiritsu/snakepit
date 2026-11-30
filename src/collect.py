#!/usr/bin/env python3
"""Collect the best witness for every cell that beats the benchmark table.

Reads the benchmark witnesses and every search output in runs/ (best_n<N>*.jsonl, propagated_n<N>.jsonl), keeps the
pit with the most edges for each (n, k), and writes
  results/improved_n<N>.jsonl   one line per improved cell, in the benchmark's witness format
  results/table.md              cell | previous record (benchmark source) | new value | gain | forest bound
Run verify.py on the .jsonl files afterwards; this script trusts nothing it reads except through its own quick check.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "third_party", "Snake-in-the-Box", "Snakepits")


def check(n, vs):
    """(components, edges) of the induced subgraph; asserts max degree <= 2 and no cycle."""
    s = set(vs)
    assert len(s) == len(vs)
    parent = {v: v for v in vs}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    edges = 0
    for v in vs:
        nb = [v ^ (1 << j) for j in range(n) if (v ^ (1 << j)) in s]
        assert len(nb) <= 2
        for w in nb:
            if v < w:
                ra, rb = find(v), find(w)
                assert ra != rb
                parent[ra] = rb
                edges += 1
    return len({find(v) for v in vs}), edges


def clean_source(src):
    m = re.match(r"move from \((\d+),(\d+)\)", src)
    if m:
        return "one-vertex move from a (%s,%s) pit" % (m.group(1), m.group(2))
    m = re.match(r"cpsat-cell (\w+)", src)
    if m:
        return "CP-SAT cell search (%s)" % m.group(1)
    return src


def main():
    table = {}
    for line in open(os.path.join(DATA, "witnesses.jsonl")):
        w = json.loads(line)
        table[(w["n"], w["k"])] = (w["L"], w["source"])
    best = {}
    runs = os.path.join(ROOT, "runs")
    for name in sorted(os.listdir(runs)):
        if re.match(r"(best|propagated)_n\d+.*\.jsonl$", name):
            for line in open(os.path.join(runs, name)):
                w = json.loads(line)
                key = (w["n"], w["k"])
                if w["L"] > table[key][0] and w["L"] > best.get(key, {"L": -1})["L"]:
                    best[key] = w
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    rows = []
    for n in sorted({n for n, _ in best}):
        path = os.path.join(ROOT, "results", "improved_n%d.jsonl" % n)
        with open(path, "w") as f:
            for (m, k) in sorted(key for key in best if key[0] == n):
                w = best[(m, k)]
                vs = sorted(w["vertices"])
                c, e = check(n, vs)
                assert (c, e) == (k, w["L"]), ((n, k), c, e, w["L"])
                f.write(json.dumps({"n": n, "k": k, "L": e, "vertices": vs,
                                    "source": clean_source(w["source"])}) + "\n")
                L0, src0 = table[(n, k)]
                rows.append((n, k, L0, src0, e, (1 << (n - 1)) - k, "results/improved_n%d.jsonl" % n))
        print("wrote", path, sum(1 for r in rows if r[0] == n), "cells")
    with open(os.path.join(ROOT, "results", "table.md"), "w") as f:
        f.write("| n | k | previous L(n,k) | source of previous | new L(n,k) | gain | forest bound 2^(n-1)-k |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for n, k, L0, src0, e, fb, _ in rows:
            f.write("| %d | %d | %d | %s | **%d** | +%d | %d |\n" % (n, k, L0, src0, e, e - L0, fb))
    # proved upper bounds: an UNSAT answer to "k components and >= E edges" proves L(n,k) <= E - 1
    for name in sorted(os.listdir(runs)):
        m = re.match(r"bounds_close_n(\d+)\.jsonl$", name)
        if not m:
            continue
        n = int(m.group(1))
        ub = {}
        for line in open(os.path.join(runs, name)):
            r = json.loads(line)
            if r["result"] == "UNSAT":
                ub[r["k"]] = min(ub.get(r["k"], 10 ** 9), r["E"] - 1)
        path = os.path.join(ROOT, "results", "upper_bounds_n%d.jsonl" % n)
        with open(path, "w") as f:
            for k in sorted(ub):
                lower = max(table[(n, k)][0], best[(n, k)]["L"] if (n, k) in best else -1)
                f.write(json.dumps({"n": n, "k": k, "U": ub[k], "lower": lower, "exact": ub[k] == lower}) + "\n")
        print("wrote", path, len(ub), "upper bounds,", sum(1 for k in ub if ub[k] == max(
            table[(n, k)][0], best[(n, k)]["L"] if (n, k) in best else -1)), "exact")
    for n in sorted({r[0] for r in rows}):
        rs = [r for r in rows if r[0] == n]
        print("n=%d: %d cells, total gain %d, largest gain %d" %
              (n, len(rs), sum(r[4] - r[2] for r in rs), max(r[4] - r[2] for r in rs)))


if __name__ == "__main__":
    main()

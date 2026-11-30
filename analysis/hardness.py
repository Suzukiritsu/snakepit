#!/usr/bin/env python3
"""Do simple parameters of a Q8 sub-case predict how hard the SAT solver finds it?

Pre-registered (this file was committed before any per-sub-case outcome was looked at).

Data: the 451 sub-cases of Fab run 335852971 (cube3 split of "Q8, exactly k components, >= 105 edges": all 91 of k = 23,
all 260 of k = 22, and a random sample of 100 from k = 2..21 drawn with seed 20261130), each solved once by Glucose 4.2
(PySAT) with a 14,400 s limit, one sub-case per single-core job; plus, where available, the re-check of the k = 22, 23
sub-cases by CaDiCaL 1.5.3 without the translation lex-leader constraints (Fab run 335853500).

Hardness: wall-clock seconds of the solve call (single-threaded). Glucose logged no conflict counts, so time is the
measure; each job's node type is recorded because the partitions have different CPUs. A time-out is censored at the
limit: it counts as slow and ranks above every finished sub-case. All statistics are rank-based.

Features (each a property of the sub-case before solving; A = half with bit 0 = 0, B = the other half, c0 = cross edges):
  k         components of the whole pit
  kA, kB    components of the pit inside A, inside B (kA = vA - eA, kB = vB - eB)
  c0        edges between A and B (the least-used direction)
  eA, eB    edges inside A, inside B
  vA, vB    vertices in A, in B
  slackA    U(kA) - eA: distance of half A from the Q7 bound used in the split (U = exact L(7,k) for k <= 8, else min(52, 64-k))
  slackB    U(kB) - eB
  freeA     64 - vA: unused vertices of half A (64 = forest bound for Q7)
  freeB     64 - vB
  imbalance |eA - eB|

Tests:
  1. Spearman correlation of each feature with hardness, all sub-cases solved by Glucose (n reported).
  2. Slow = at least 600 s (fixed in advance; time-outs are slow). Best single-feature threshold rule
     "slow iff f >= t" or "slow iff f <= t", chosen by accuracy on the fit part, evaluated on the held-out part against
     the majority-class baseline (the fit part's majority class). Split 1: fit on k = 22, test on k = 23 + sample.
     Split 2: fit on k = 23 + sample, test on k = 22.
  3. One multivariate check: a depth-2 decision tree (exhaustive search over feature/threshold at each node), same splits.
  4. Glucose vs CaDiCaL: Spearman correlation of their times on the sub-cases both solved.

  hardness.py build    (proofs/ raw files -> analysis/subcase_times.csv)
  hardness.py analyse  (analysis/subcase_times.csv -> every number, printed)
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "analysis", "subcase_times.csv")
LIMIT = 14400.0
SLOW = 600.0
Q7HEAD = [50, 50, 50, 52, 51, 50, 49, 48]
FEATURES = ["k", "kA", "kB", "c0", "eA", "eB", "vA", "vB", "slackA", "slackB", "freeA", "freeB", "imbalance"]


def U7(j):
    return Q7HEAD[j - 1] if j <= 8 else min(52, 64 - j)


# ---------------------------------------------------------------- build
def build():
    raw = os.path.join(ROOT, "proofs")
    cubes = [json.loads(l) for l in open(os.path.join(raw, "cubes", "v3_n8_run1.jsonl"))]
    nodes = {}
    sacct = os.path.join(raw, "sacct_run1.txt")
    if os.path.exists(sacct):
        for line in open(sacct):
            parts = line.split("|")
            m = re.match(r"\d+_(\d+)$", parts[0].strip())
            if m and len(parts) >= 3:
                nodes[("glucose", int(m.group(1)))] = (parts[1].strip(), re.sub(r"-\d+$", "", parts[2].strip()))
    sacct2 = os.path.join(raw, "sacct_recheck.txt")
    if os.path.exists(sacct2):
        for line in open(sacct2):
            parts = line.split("|")
            m = re.match(r"\d+_(\d+)$", parts[0].strip())
            if m and len(parts) >= 3:
                nodes[("cadical", int(m.group(1)))] = (parts[1].strip(), re.sub(r"-\d+$", "", parts[2].strip()))
    rows = []

    def add(solver, task, cube, res, limit):
        kA, kB = cube["vA"] - cube["eA"], cube["vB"] - cube["eB"]
        t = res["seconds"] if res else None
        status = res["result"] if res else "MISSING"
        if status == "TIMEOUT":
            t = limit
        part, node = nodes.get((solver, task), ("", ""))
        k = cube["k"]
        rows.append({
            "id": cube["id"], "group": "k23" if k == 23 else "k22" if k == 22 else "sample", "solver": solver,
            "k": k, "Ef": cube["Ef"], "kA": kA, "kB": kB, "c0": cube["c0"], "eA": cube["eA"], "eB": cube["eB"],
            "vA": cube["vA"], "vB": cube["vB"], "slackA": U7(kA) - cube["eA"], "slackB": U7(kB) - cube["eB"],
            "freeA": 64 - cube["vA"], "freeB": 64 - cube["vB"], "imbalance": abs(cube["eA"] - cube["eB"]),
            "status": status, "seconds": t, "censored": int(status == "TIMEOUT"), "limit": limit, "task": task,
            "partition": part, "node_type": node})

    for i, cube in enumerate(cubes):
        f = os.path.join(raw, "results", "v3_n8_run1_p%d.jsonl" % i)
        res = [json.loads(l) for l in open(f)] if os.path.exists(f) else []
        res = [r for r in res if r["id"] == cube["id"]]
        add("glucose", i, cube, res[-1] if res else None, LIMIT)
    rc = os.path.join(raw, "cubes", "v3_n8_k2223.jsonl")
    if os.path.exists(rc):
        for i, line in enumerate(open(rc)):
            cube = json.loads(line)
            f = os.path.join(raw, "results", "recheck_k2223_p%d.jsonl" % i)
            res = [json.loads(l) for l in open(f)] if os.path.exists(f) else []
            res = [r for r in res if r["id"] == cube["id"]]
            if res:
                add("cadical", i, cube, res[-1], 21600.0)
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("wrote", CSV, len(rows), "rows")


# ---------------------------------------------------------------- statistics
def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(xs, ys):
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    return cov / (vx * vy) ** 0.5 if vx > 0 and vy > 0 else float("nan")


def best_stump(rows, labels):
    """Best rule 'slow iff f >= t' or 'slow iff f <= t' by accuracy; ties broken by feature order, then threshold."""
    best = (-1, None)
    n = len(rows)
    for f in FEATURES:
        for t in sorted({r[f] for r in rows}):
            for d in (">=", "<="):
                pred = [(r[f] >= t) if d == ">=" else (r[f] <= t) for r in rows]
                acc = sum(p == y for p, y in zip(pred, labels)) / n
                if acc > best[0]:
                    best = (acc, (f, d, t))
    return best


def apply_stump(rule, r):
    f, d, t = rule
    return (r[f] >= t) if d == ">=" else (r[f] <= t)


def fit_tree(rows, labels, depth=2):
    """Depth-limited tree: leaf = majority label; split chosen by exhaustive search maximising accuracy."""
    maj = sum(labels) * 2 >= len(labels)
    if depth == 0 or len(set(labels)) <= 1:
        return ("leaf", maj)
    best = (sum(y == maj for y in labels), ("leaf", maj))
    for f in FEATURES:
        for t in sorted({r[f] for r in rows}):
            left = [i for i, r in enumerate(rows) if r[f] < t]
            right = [i for i, r in enumerate(rows) if r[f] >= t]
            if not left or not right:
                continue
            lt = fit_tree([rows[i] for i in left], [labels[i] for i in left], depth - 1)
            rt = fit_tree([rows[i] for i in right], [labels[i] for i in right], depth - 1)
            node = ("split", f, t, lt, rt)
            score = sum(predict_tree(node, r) == y for r, y in zip(rows, labels))
            if score > best[0]:
                best = (score, node)
    return best[1]


def predict_tree(node, r):
    if node[0] == "leaf":
        return node[1]
    _, f, t, lt, rt = node
    return predict_tree(lt if r[f] < t else rt, r)


def analyse():
    rows = list(csv.DictReader(open(CSV)))
    for r in rows:
        for f in FEATURES + ["seconds", "censored"]:
            r[f] = float(r[f]) if r[f] not in ("", "None") else None
    g = [r for r in rows if r["solver"] == "glucose" and r["status"] in ("UNSAT", "TIMEOUT", "SAT")]
    print("Glucose sub-cases with a result: n = %d (UNSAT %d, TIMEOUT %d, SAT %d)" % (
        len(g), sum(r["status"] == "UNSAT" for r in g), sum(r["status"] == "TIMEOUT" for r in g),
        sum(r["status"] == "SAT" for r in g)))
    times = [r["seconds"] for r in g]
    print("time quantiles (s): min %.0f, median %.0f, 90%% %.0f, max %.0f" % (
        min(times), sorted(times)[len(times) // 2], sorted(times)[int(0.9 * (len(times) - 1))], max(times)))
    print("\n1. Spearman correlation with time (n = %d):" % len(g))
    for f in FEATURES:
        print("   %-9s %+.3f" % (f, spearman([r[f] for r in g], times)))
    lab = lambda r: r["seconds"] >= SLOW
    print("\n2./3. slow = time >= %.0f s; held-out evaluation" % SLOW)
    splits = [("fit k=22 -> test k=23+sample", lambda r: r["group"] == "k22"),
              ("fit k=23+sample -> test k=22", lambda r: r["group"] != "k22")]
    for name, is_fit in splits:
        fit = [r for r in g if is_fit(r)]
        test = [r for r in g if not is_fit(r)]
        yf, yt = [lab(r) for r in fit], [lab(r) for r in test]
        maj = sum(yf) * 2 >= len(yf)
        base = sum(y == maj for y in yt) / len(yt)
        acc_fit, rule = best_stump(fit, yf)
        acc_test = sum(apply_stump(rule, r) == y for r, y in zip(test, yt)) / len(yt)
        tree = fit_tree(fit, yf)
        acc_tree = sum(predict_tree(tree, r) == y for r, y in zip(test, yt)) / len(yt)
        print("   %s: fit n = %d (slow %d), test n = %d (slow %d)" % (name, len(fit), sum(yf), len(test), sum(yt)))
        print("      majority baseline (predict %s): test accuracy %.3f" % ("slow" if maj else "fast", base))
        print("      best stump on fit: slow iff %s %s %g (fit accuracy %.3f) -> test accuracy %.3f" % (
            rule[0], rule[1], rule[2], acc_fit, acc_test))
        print("      depth-2 tree -> test accuracy %.3f   tree: %s" % (acc_tree, tree))
    c = {r["id"]: r for r in rows if r["solver"] == "cadical" and r["status"] in ("UNSAT", "SAT")}
    pairs = [(r["seconds"], c[r["id"]]["seconds"]) for r in g if r["id"] in c and r["status"] == "UNSAT"]
    if pairs:
        print("\n4. Glucose vs CaDiCaL times on the same sub-cases: n = %d, Spearman %+.3f; CaDiCaL results %s" % (
            len(pairs), spearman([a for a, _ in pairs], [b for _, b in pairs]),
            sorted({r["status"] for r in rows if r["solver"] == "cadical"})))


if __name__ == "__main__":
    {"build": build, "analyse": analyse}[sys.argv[1]]()

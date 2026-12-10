#!/usr/bin/env python3
"""Remaining-cost projection for Lambda(8) = 104 (protocol: analysis/estimate_protocol.md).

Input: JSONL result lines (bench4.py output) of the cost sample (est60 + est105b) and of the production runs.
  project_cost.py SAMPLE.jsonl [PRODUCTION.jsonl]
Only E = 105 sub-cases of k = 2..17 in the sample enter the estimate (population 3,045). A TIMEOUT counts as its
limit (7,200 s), so the projected mean is a lower bound when any sample case timed out.
"""
import json
import math
import random
import re
import sys

POP = 3045                      # E = 105 sub-cases, k = 2..17 (exact-E, --q7tail48)
CORES = 128


def load(path):
    rows = []
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if "result" not in r or "solve_s" not in r:
            continue
        m = re.match(r"n(\d)k(\d+)\.E(\d+)", r["id"])
        r["n_"], r["k_"], r["E_"] = int(m.group(1)), int(m.group(2)), int(m.group(3))
        rows.append(r)
    return rows


def clopper_pearson(x, n, a=0.05):
    from math import comb
    def cdf(p, kk):
        return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(kk + 1))
    def solve(f, lo=0.0, hi=1.0):
        for _ in range(100):
            mid = (lo + hi) / 2
            if f(mid):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    lower = 0.0 if x == 0 else solve(lambda p: 1 - cdf(p, x - 1) < a / 2)
    upper = 1.0 if x == n else solve(lambda p: cdf(p, x) > a / 2)
    return lower, upper


def main():
    sample = [r for r in load(sys.argv[1]) if r["n_"] == 8 and r["E_"] == 105 and 2 <= r["k_"] <= 17
              and r.get("config") == "v3" and r.get("solver") == "kissat404"]
    seen = {}
    for r in sample:                    # one result per sub-case (a requeued task may write twice)
        seen[r["id"]] = r
    sample = list(seen.values())
    t = [r["solve_s"] if r["result"] != "TIMEOUT" else r.get("limit", 7200.0) for r in sample]
    to = sum(r["result"] == "TIMEOUT" for r in sample)
    sat = [r["id"] for r in sample if r["result"] == "SAT"]
    n = len(t)
    mean = sum(t) / n
    rng = random.Random(20261212)
    boots = sorted(sum(rng.choice(t) for _ in range(n)) / n for _ in range(10000))
    lo, hi = boots[249], boots[9749]
    tlo, thi = clopper_pearson(to, n)
    print("sample: %d E=105 sub-cases (k=2..17), %d UNSAT, %d TIMEOUT, SAT: %s" % (
        n, sum(r["result"] == "UNSAT" for r in sample), to, sat or "none"))
    print("time per sub-case: mean %.0f s, median %.0f s, max %.0f s" % (mean, sorted(t)[(n - 1) // 2], max(t)))
    print("time-out share %d/%d = %.1f%%, exact 95%% CI [%.1f%%, %.1f%%]" % (to, n, 100 * to / n, 100 * tlo, 100 * thi))
    kh = POP * mean / 3600
    print("Kissat first pass, k=2..17: %.0f core-h (bootstrap 95%% CI %.0f-%.0f)%s" % (
        kh, POP * lo / 3600, POP * hi / 3600, " -- LOWER BOUND (time-outs counted at the limit)" if to else ""))
    by_k = {}
    for r, x in zip(sample, t):
        by_k.setdefault(r["k_"], []).append(x)
    print("by k (n, mean s):", " ".join("k%d:%d/%.0f" % (k, len(v), sum(v) / len(v)) for k, v in sorted(by_k.items())))
    if len(sys.argv) > 2:
        prod = load(sys.argv[2])
        pk = {}
        for r in prod:
            if r["n_"] == 8 and r["E_"] == 105 and r.get("config") == "v3":
                pk.setdefault((r["k_"], r["solver"]), {})[r["id"]] = r
        for (k, s), d in sorted(pk.items(), reverse=True):
            ts = [r["solve_s"] for r in d.values()]
            res = {}
            for r in d.values():
                res[r["result"]] = res.get(r["result"], 0) + 1
            print("production k=%d %s: %d done %s, sum %.1f core-h, mean %.0f s, max %.0f s" % (
                k, s, len(ts), res, sum(ts) / 3600, sum(ts) / len(ts), max(ts)))
    print("wall-clock for the Kissat pass at %d cores: %.1f h" % (CORES, kh / CORES))


if __name__ == "__main__":
    main()

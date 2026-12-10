#!/usr/bin/env python3
"""Shape of the Q8 solve-time distribution (protocol: analysis/distribution_protocol.md).

  distribution.py RESULTS.jsonl [REPEATS.jsonl]
RESULTS: first-pass Kissat lines (bench4.py output). REPEATS: other runs of the same sub-cases (noise check).
"""
import json
import math
import random
import re
import sys

import numpy as np

BIN = 0.25
SEED = 20261210


def load(path):
    out = {}
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if r.get("config") != "v3" or r.get("solver") != "kissat404" or "result" not in r or "solve_s" not in r:
            continue
        m = re.match(r"n8k(\d+)\.E(\d+)", r["id"])
        if not m or int(m.group(2)) != 105:
            continue
        out.setdefault(r["id"], r)          # first finished run per sub-case
    return out


def cpu_short(c):
    return "EPYC 9R14" if "9R14" in c else ("Xeon 8375C" if "8375C" in c else (c or "?"))


def histogram(vals, lo, hi):
    nb = int(math.ceil((hi - lo) / BIN))
    h = [0] * nb
    for v in vals:
        h[min(nb - 1, int((v - lo) / BIN))] += 1
    return h


def em(x, K, starts=20):
    rng = random.Random(SEED)
    n = len(x)
    best = None
    for _ in range(starts):
        mu = np.array(sorted(rng.sample(list(x), K)), dtype=float)
        sd = np.full(K, x.std() + 1e-9)
        w = np.full(K, 1.0 / K)
        ll_old = -np.inf
        for _ in range(500):
            dens = np.array([w[j] / (sd[j] * math.sqrt(2 * math.pi)) * np.exp(-0.5 * ((x - mu[j]) / sd[j]) ** 2)
                             for j in range(K)])
            tot = dens.sum(axis=0) + 1e-300
            ll = np.log(tot).sum()
            r = dens / tot
            nk = r.sum(axis=1) + 1e-12
            w = nk / n
            mu = (r * x).sum(axis=1) / nk
            sd = np.sqrt((r * (x - mu[:, None]) ** 2).sum(axis=1) / nk) + 1e-3
            if ll - ll_old < 1e-9:
                break
            ll_old = ll
        if best is None or ll > best[0]:
            best = (ll, w, mu, sd)
    ll, w, mu, sd = best
    p = 3 * K - 1
    return ll, -2 * ll + p * math.log(n), w, mu, sd


def main():
    res = load(sys.argv[1])
    rows = list(res.values())
    n = len(rows)
    to = [r for r in rows if r["result"] == "TIMEOUT"]
    fin = [r for r in rows if r["result"] != "TIMEOUT"]
    lt = np.array([math.log10(max(r["solve_s"], 1e-2)) for r in fin])
    print("sub-cases: %d, finished %d, time-outs %d (%.1f%%), SAT: %s" % (
        n, len(fin), len(to), 100 * len(to) / max(n, 1), [r["id"] for r in rows if r["result"] == "SAT"] or "none"))
    lo = math.floor(lt.min() / BIN) * BIN
    hi = math.ceil((lt.max() + 1e-9) / BIN) * BIN
    groups = {"all": fin}
    for r in fin:
        groups.setdefault(cpu_short(r.get("cpu", "")), []).append(r)
    for g, rs in groups.items():
        v = [math.log10(max(r["solve_s"], 1e-2)) for r in rs]
        h = histogram(v, lo, hi)
        print("histogram %-10s (n=%d):" % (g, len(rs)), " ".join("%s:%d" % ("%.0f" % 10 ** (lo + i * BIN), c)
                                                              for i, c in enumerate(h)))
    print("time-out bar: %d" % len(to))
    ll1, bic1, *_ = em(lt, 1)
    ll2, bic2, w, mu, sd = em(lt, 2)
    D = math.sqrt(2) * abs(mu[0] - mu[1]) / math.sqrt(sd[0] ** 2 + sd[1] ** 2)
    print("mixture: BIC1 %.1f, BIC2 %.1f (BIC1 - BIC2 = %.1f); components: w %s, mean %s s, sd %s decades; Ashman D %.2f"
          % (bic1, bic2, bic1 - bic2, np.round(w, 2), [round(10 ** m) for m in mu], np.round(sd, 2), D))
    h = histogram(list(lt), lo, hi)
    top = sorted(range(len(h)), key=lambda i: -h[i])[:2]
    a, b = sorted(top)
    valley = min(h[a:b + 1]) if b > a + 1 else None
    gap_ok = valley is not None and valley < 0.5 * min(h[a], h[b])
    crit = {"time-outs < 5%": len(to) / max(n, 1) < 0.05, "BIC drop >= 10": bic1 - bic2 >= 10, "Ashman D > 2": D > 2,
            "valley < half the lower peak": gap_ok}
    print("criteria:", crit, "->", "TWO-HUMPED" if all(crit.values()) else "not two-humped by the protocol")
    if len(sys.argv) > 2:
        rep = {}
        for line in open(sys.argv[2]):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r.get("id") in res and r.get("result") == "UNSAT" and res[r["id"]]["result"] == "UNSAT":
                rep[r["id"]] = r
        ratios = sorted(rep[i]["solve_s"] / res[i]["solve_s"] for i in rep)
        if ratios:
            print("noise check: %d sub-cases run twice; time ratio median %.2f, range %.2f-%.2f" % (
                len(ratios), ratios[len(ratios) // 2], ratios[0], ratios[-1]))


if __name__ == "__main__":
    main()

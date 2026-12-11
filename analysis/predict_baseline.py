#!/usr/bin/env python3
"""Simple difficulty baseline for Q8 sub-cases, as fixed in analysis/predict_baseline_protocol.md (with its amendment).

Reads analysis/train/runs.jsonl and analysis/train/running_snapshot.txt; writes analysis/predict_baseline_results.json
and analysis/predict_baseline.png. Needs numpy, scipy, matplotlib.
  python analysis/predict_baseline.py [--snapshot-label LABEL]
"""
import argparse
import json
import math
import os
from collections import defaultdict

import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TRAIN = os.path.join(HERE, "train")
T0 = 7200.0
FEATS = ["slackA", "slackB", "roomA", "roomB", "free", "c0", "k", "intel"]
LOO_K = (17, 18, 19, 20, 21)
SEED = 1


def secs(m):
    d = 0
    if "-" in m:
        d, m = m.split("-")
        d = int(d)
    p = [int(x) for x in m.split(":")]
    while len(p) < 3:
        p = [0] + p
    return d * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def load(n, k=None):
    """One row per sub-case: features, observed time t (seconds, <= T0), censored flag."""
    feat, recs = {}, defaultdict(list)
    for line in open(os.path.join(TRAIN, "runs.jsonl")):
        r = json.loads(line)
        if r["n"] != n or r["depth"] != 0 or (k is not None and r["k"] != k):
            continue
        if r.get("free") is not None:
            feat[r["id"]] = r
        else:
            feat.setdefault(r["id"], r)
        if r["config"] == "v3" and r["solver"] == "kissat404" and r["limit"] >= T0 and r["result"] in (
                "UNSAT", "SAT", "TIMEOUT"):
            if r["result"] == "SAT":
                raise SystemExit("SAT result for %s: stop" % r["id"])
            recs[r["id"]].append(r)
    rows = {}
    for i, rs in recs.items():
        fin = [r for r in rs if r["result"] == "UNSAT" and r["time_s"] < T0]
        if fin:
            r = min(fin, key=lambda q: q["time_s"])
            rows[i] = (r["time_s"], False, r["cpu"])
        else:
            rows[i] = (T0, True, rs[0]["cpu"])
    n_running = 0
    if n == 8:
        for line in open(os.path.join(TRAIN, "running_snapshot.txt")):
            if line.startswith("#"):
                continue
            p = line.split()
            if len(p) < 9 or p[2] != "v3" or p[3] != "kissat404" or "_n8_" not in p[0]:
                continue
            if secs(p[5]) >= T0 and p[1] not in rows and p[1] in feat:
                rows[p[1]] = (T0, True, None)
                n_running += 1
    out = []
    for i, (t, c, cpu) in sorted(rows.items()):
        f = feat[i]
        d = {key: f[key] for key in ("id", "k", "E", "c0", "kA", "eA", "vA", "kB", "eB", "vB",
                                     "slackA", "slackB", "roomA", "roomB", "free")}
        d.update(t=t, cens=c, cpu=cpu, intel=1.0 if cpu and "Intel" in cpu else 0.0)
        out.append(d)
    return out, n_running


def X(rows):
    return np.array([[float(r[f]) for f in FEATS] for r in rows])


def yobs(rows):
    return np.array([math.log10(r["t"]) for r in rows]), np.array([r["cens"] for r in rows])


# ---- models -------------------------------------------------------------------------------------------------------

def slack_rule(rows):
    return np.array([float(r["slackA"] + r["slackB"]) for r in rows])


class Tobit:
    def fit(self, rows):
        x = X(rows)
        self.mu, self.sd = x.mean(0), x.std(0)
        self.sd[self.sd == 0] = 1.0
        z = np.c_[np.ones(len(rows)), (x - self.mu) / self.sd]
        y, c = yobs(rows)
        cy = math.log10(T0)

        def nll(th):
            b, s = th[:-1], math.exp(th[-1])
            m = z @ b
            lu = stats.norm.logpdf((y[~c] - m[~c]) / s) - math.log(s)
            lc = stats.norm.logsf((cy - m[c]) / s)
            return -(lu.sum() + lc.sum())

        th0 = np.r_[np.zeros(z.shape[1]), 0.0]
        th0[0] = y.mean()
        res = optimize.minimize(nll, th0, method="L-BFGS-B")
        self.b, self.s, self.ok = res.x[:-1], math.exp(res.x[-1]), bool(res.success)
        return self

    def predict(self, rows):
        x = (X(rows) - self.mu) / self.sd
        return np.c_[np.ones(len(rows)), x] @ self.b


class Tree:
    def __init__(self, depth=3, leaf=20):
        self.depth, self.leaf = depth, leaf

    def fit(self, rows):
        x = X(rows)
        y, _ = yobs(rows)
        self.root = self._grow(x, y, self.depth)
        return self

    def _grow(self, x, y, d):
        node = {"v": float(y.mean())}
        if d == 0 or len(y) < 2 * self.leaf:
            return node
        best = None
        for j in range(x.shape[1]):
            order = np.argsort(x[:, j], kind="stable")
            xs, ys = x[order, j], y[order]
            cs, cs2 = np.cumsum(ys), np.cumsum(ys ** 2)
            tot, tot2, n = cs[-1], cs2[-1], len(ys)
            for i in range(self.leaf, n - self.leaf + 1):
                if xs[i - 1] == xs[i]:
                    continue
                l, r = i, n - i
                sse = (cs2[i - 1] - cs[i - 1] ** 2 / l) + ((tot2 - cs2[i - 1]) - (tot - cs[i - 1]) ** 2 / r)
                if best is None or sse < best[0] - 1e-12:
                    best = (sse, j, (xs[i - 1] + xs[i]) / 2)
        if best is None:
            return node
        _, j, thr = best
        m = x[:, j] <= thr
        node.update(f=FEATS[j], j=j, thr=float(thr), lo=self._grow(x[m], y[m], d - 1), hi=self._grow(x[~m], y[~m], d - 1))
        return node

    def predict(self, rows):
        out = []
        for xi in X(rows):
            nd = self.root
            while "j" in nd:
                nd = nd["lo"] if xi[nd["j"]] <= nd["thr"] else nd["hi"]
            out.append(nd["v"])
        return np.array(out)


# ---- metrics ------------------------------------------------------------------------------------------------------

def rank_target(rows):
    y, c = yobs(rows)
    y = y.copy()
    y[c] = math.log10(T0) + 1.0          # censored: tied, above every finished time
    return y


def spearman(score, rows):
    if np.all(score == score[0]):
        return 0.0
    return float(stats.spearmanr(score, rank_target(rows)).correlation)


def hard_set(rows):
    n = len(rows)
    m = math.ceil(0.1 * n)
    c = np.array([r["cens"] for r in rows])
    if c.sum() > m:
        return set(np.flatnonzero(c))
    y = rank_target(rows)
    return set(np.argsort(-y, kind="stable")[:m])


def topk_hits(score, rows, rng_order):
    """(hits, |H|) with P = the |H| highest scores, ties broken by a fixed random order."""
    H = hard_set(rows)
    if np.all(score == score[0]):
        return len(H) * len(H) / len(rows), len(H)          # expectation for a random order
    order = sorted(range(len(rows)), key=lambda i: (-score[i], rng_order[i]))
    P = set(order[:len(H)])
    return len(H & P), len(H)


def harrell_c(score, rows):
    y, c = yobs(rows)
    num = den = 0.0
    for i in range(len(rows)):
        if c[i]:
            continue
        for j in range(len(rows)):
            if y[i] < y[j] or (c[j] and y[i] <= y[j] and i != j):
                den += 1
                num += 1.0 if score[i] < score[j] else 0.5 if score[i] == score[j] else 0.0
    return num / den if den else float("nan")


def evaluate(groups, rng):
    """groups: list of (rows, {model: score array}). Weighted Spearman, total top-10% hits, weighted C."""
    out = {}
    N = sum(len(r) for r, _ in groups)
    for name in groups[0][1]:
        sp = sum(len(r) * spearman(s[name], r) for r, s in groups) / N
        hits = sum(topk_hits(s[name], r, rng[id(r)])[0] for r, s in groups)
        H = sum(topk_hits(s[name], r, rng[id(r)])[1] for r, s in groups)
        cc = sum(len(r) * harrell_c(s[name], r) for r, s in groups) / N
        out[name] = {"spearman": round(sp, 3), "top10_hits": round(hits, 2), "top10_size": H,
                     "top10_recall": round(hits / H, 3), "harrell_c": round(cc, 3)}
    return out


def bootstrap_diff(groups, a, b, reps=2000):
    rs = np.random.default_rng(SEED)
    N = sum(len(r) for r, _ in groups)
    diffs = []
    for _ in range(reps):
        tot = 0.0
        for rows, s in groups:
            idx = rs.integers(0, len(rows), len(rows))
            rr = [rows[i] for i in idx]
            tot += len(rows) * (spearman(s[a][idx], rr) - spearman(s[b][idx], rr))
        diffs.append(tot / N)
    return [round(float(np.percentile(diffs, 2.5)), 3), round(float(np.percentile(diffs, 97.5)), 3)]


def scores(train, test):
    tb = Tobit().fit(train)
    tr = Tree().fit(train)
    return {"constant": np.zeros(len(test)), "slack": slack_rule(test), "tobit": tb.predict(test),
            "tree": tr.predict(test), "k_alone": -np.array([float(r["k"]) for r in test])}, tb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot-label", default="11 Dec 02:01 UTC")
    a = ap.parse_args()
    rows, n_running = load(8)
    q7, _ = load(7, k=4)
    res = {"snapshot": a.snapshot_label, "T0": T0, "features": FEATS}
    byk = defaultdict(lambda: [0, 0])
    for r in rows:
        byk[r["k"]][int(r["cens"])] += 1
    res["q8"] = {"subcases": len(rows), "censored": int(sum(r["cens"] for r in rows)), "censored_from_running": n_running,
                 "by_k_finished_censored": {k: v for k, v in sorted(byk.items())}}
    perm = np.random.default_rng(SEED)

    def rng_for(rs):
        return {id(rs): perm.permutation(len(rs))}

    # primary: leave-one-k-out
    groups, rngs, pooled_rows, pooled = [], {}, [], defaultdict(list)
    fold_info = {}
    for k in LOO_K:
        test = [r for r in rows if r["k"] == k]
        train = [r for r in rows if r["k"] != k]
        s, tb = scores(train, test)
        groups.append((test, s))
        rngs.update(rng_for(test))
        fold_info[k] = {"n": len(test), "censored": int(sum(r["cens"] for r in test)), "tobit_converged": tb.ok,
                        "per_model_spearman": {m: round(spearman(v, test), 3) for m, v in s.items()}}
        pooled_rows += test
        for m, v in s.items():
            pooled[m].append(v)
    res["loo_k"] = {"folds": fold_info, "metrics": evaluate(groups, rngs),
                    "tobit_minus_slack_spearman_95ci": bootstrap_diff(groups, "tobit", "slack"),
                    "tree_minus_slack_spearman_95ci": bootstrap_diff(groups, "tree", "slack")}
    ps = {m: np.concatenate(v) for m, v in pooled.items()}
    res["loo_k"]["pooled_spearman"] = {m: round(spearman(v, pooled_rows), 3) for m, v in ps.items()}
    # CPU check: AMD-only rows of the held-out predictions
    amd_groups, amd_rngs = [], {}
    for test, s in groups:
        keep = [i for i, r in enumerate(test) if r["cpu"] and "AMD" in r["cpu"]]
        if len(keep) >= 10:
            tr = [test[i] for i in keep]
            amd_groups.append((tr, {m: v[keep] for m, v in s.items()}))
            amd_rngs.update(rng_for(tr))
    res["loo_k"]["amd_only"] = evaluate(amd_groups, amd_rngs) if amd_groups else None
    res["loo_k"]["amd_only_n"] = sum(len(g[0]) for g in amd_groups)
    m = res["loo_k"]["metrics"]
    ci = res["loo_k"]["tobit_minus_slack_spearman_95ci"]
    res["success"] = bool(ci[0] > 0 and m["tobit"]["top10_recall"] >= m["slack"]["top10_recall"])
    # original split: counts only
    lo = [r for r in rows if r["k"] <= 11]
    res["orig_split_test_k_le_11"] = {"n": len(lo), "finished": int(sum(not r["cens"] for r in lo))}
    # random split, mirror pairs together
    key = lambda r: (r["k"], r["E"], r["c0"], tuple(sorted([(r["kA"], r["eA"]), (r["kB"], r["eB"])])))
    gk = sorted({key(r) for r in rows})
    rs = np.random.default_rng(SEED)
    test_keys = set(gk[i] for i in rs.permutation(len(gk))[:round(0.3 * len(gk))])
    te = [r for r in rows if key(r) in test_keys]
    tr = [r for r in rows if key(r) not in test_keys]
    s, _ = scores(tr, te)
    res["random_split"] = {"n_test": len(te), "censored_test": int(sum(r["cens"] for r in te)),
                           "metrics": evaluate([(te, s)], rng_for(te))}
    # Q7 transfer: fitted on all Q8
    s, tb_all = scores(rows, q7)
    res["q7_transfer"] = {"n": len(q7), "censored": int(sum(r["cens"] for r in q7)),
                          "metrics": evaluate([(q7, s)], rng_for(q7))}
    res["tobit_all_q8"] = {"coef_standardised": dict(zip(["intercept"] + FEATS, [round(float(b), 3) for b in tb_all.b])),
                           "sigma": round(tb_all.s, 3)}
    tree_all = Tree().fit(rows)

    def show(nd, ind=0):
        if "j" not in nd:
            return [" " * ind + "-> %.2f" % nd["v"]]
        return [" " * ind + "%s <= %g" % (nd["f"], nd["thr"])] + show(nd["lo"], ind + 2) + \
               [" " * ind + "%s > %g" % (nd["f"], nd["thr"])] + show(nd["hi"], ind + 2)
    res["tree_all_q8"] = show(tree_all.root)
    with open(os.path.join(HERE, "predict_baseline_results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
    figure(groups, res)


def figure(groups, res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    m = res["loo_k"]["metrics"]
    jit = np.random.default_rng(SEED)
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), sharey=True)
    cmap = plt.get_cmap("viridis")
    panels = ((axes[0], "slack", "slack rule: slackA + slackB", 0.15),
              (axes[1], "tobit", "linear fit (Tobit): predicted log10 time", 0.0),
              (axes[2], "tree", "depth-3 tree: predicted log10 time (jittered)", 0.04))
    for ax, name, lab, jw in panels:
        for gi, (rows, s) in enumerate(groups):
            k = rows[0]["k"]
            y, c = yobs(rows)
            x = s[name] + jit.uniform(-jw, jw, len(rows))
            col = cmap(gi / max(1, len(groups) - 1))
            ax.scatter(x[~c], 10 ** y[~c], s=12, color=col, alpha=0.7, label="k = %d" % k)
            ax.scatter(x[c], np.full(c.sum(), T0 * 1.25), s=22, marker="^", color=col, alpha=0.9)
        ax.set_yscale("log")
        ax.axhline(T0, color="0.6", lw=0.8, ls="--")
        ax.set_xlabel(lab)
        ax.set_title("Spearman %.2f, slowest-10%% recall %.2f" % (m[name]["spearman"], m[name]["top10_recall"]),
                     fontsize=10)
    axes[0].set_ylabel("Kissat solve time (s); triangles: not done in 2 h")
    axes[0].legend(fontsize=8, loc="lower right")
    fig.suptitle("On k values held out from fitting, a depth-3 tree ranks Q8 sub-cases by solve time far better than "
                 "the slack rule (Spearman %.2f vs %.2f); a linear fit lies in between" % (
                     m["tree"]["spearman"], m["slack"]["spearman"]), fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "predict_baseline.png"), dpi=150)


if __name__ == "__main__":
    main()

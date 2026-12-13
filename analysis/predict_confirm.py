#!/usr/bin/env python3
"""Confirmation test of the frozen difficulty tree on new Q8 sub-cases (analysis/predict_baseline_protocol.md,
amendment 2).

The tree is the depth-3 tree of analysis/predict_baseline.py fitted on all 373 sub-cases of the 11 Dec snapshot. It is
refitted from that snapshot and must print exactly as tree_all_q8 in analysis/predict_baseline_results.json. Test rows
are the sub-cases of a later collection that are not among those 373, under the same rules (depth 0, Kissat 4.0.4 on
encoding v3 with a limit of at least T0 = 7,200 s, censored at T0). Scores: the frozen tree, the slack rule, a
constant. Metrics are computed within each k that has at least 10 new sub-cases and combined with weights by size.
Success: the bootstrap 95% interval of the tree-minus-slack Spearman difference lies above 0 and the tree's
slowest-10% hits are at least the slack rule's. Fewer than 50 test sub-cases in those k: too few to test.

  python analysis/predict_confirm.py OLD_DIR NEW_DIR LABEL

OLD_DIR and NEW_DIR each hold runs.jsonl and running_snapshot.txt. Writes analysis/predict_confirm_results.json.
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predict_baseline as pb  # noqa: E402

MIN_K, MIN_N = 10, 50


def show(nd, ind=0):
    if "j" not in nd:
        return [" " * ind + "-> %.2f" % nd["v"]]
    return [" " * ind + "%s <= %g" % (nd["f"], nd["thr"])] + show(nd["lo"], ind + 2) + \
           [" " * ind + "%s > %g" % (nd["f"], nd["thr"])] + show(nd["hi"], ind + 2)


def used(nd):
    return set() if "j" not in nd else {nd["f"]} | used(nd["lo"]) | used(nd["hi"])


def tree_score(root, rows):
    out = []
    for r in rows:
        nd = root
        while "j" in nd:
            nd = nd["lo"] if float(r[nd["f"]]) <= nd["thr"] else nd["hi"]
        out.append(nd["v"])
    return np.array(out)


def load_dir(d):
    pb.TRAIN = d
    return pb.load(8)


def main():
    old_dir, new_dir, label = sys.argv[1:4]
    old, _ = load_dir(old_dir)
    committed = json.load(open(os.path.join(pb.HERE, "predict_baseline_results.json")))
    assert len(old) == committed["q8"]["subcases"] == 373, len(old)
    root = pb.Tree().fit(old).root
    assert show(root) == committed["tree_all_q8"], "refitted tree differs from tree_all_q8"
    assert used(root) <= {"roomA", "roomB", "c0"}, used(root)
    seen = {r["id"] for r in old}
    rows, n_running = load_dir(new_dir)
    new = [r for r in rows if r["id"] not in seen]
    byk = defaultdict(list)
    for r in new:
        byk[r["k"]].append(r)
    perm = np.random.default_rng(pb.SEED)
    groups, rngs, per_k = [], {}, {}
    for k in sorted(byk):
        rs = byk[k]
        per_k[k] = {"n": len(rs), "censored": int(sum(r["cens"] for r in rs)), "tested": len(rs) >= MIN_K}
        if len(rs) < MIN_K:
            continue
        s = {"constant": np.zeros(len(rs)), "slack": pb.slack_rule(rs), "tree": tree_score(root, rs)}
        groups.append((rs, s))
        rngs[id(rs)] = perm.permutation(len(rs))
        per_k[k]["spearman"] = {m: round(pb.spearman(v, rs), 3) for m, v in s.items()}
        per_k[k]["top10_hits_of"] = {m: pb.topk_hits(v, rs, rngs[id(rs)]) for m, v in s.items()}
    n_test = sum(len(g[0]) for g in groups)
    res = {"snapshot": label, "T0": pb.T0, "old_subcases": len(old), "collection_subcases": len(rows),
           "collection_censored_from_running": n_running, "new_subcases": len(new),
           "new_censored": int(sum(r["cens"] for r in new)), "test_subcases": n_test, "by_k": per_k}
    if n_test < MIN_N:
        res["verdict"] = "too few to test"
    else:
        m = pb.evaluate(groups, rngs)
        ci = pb.bootstrap_diff(groups, "tree", "slack")
        ok = ci[0] > 0 and m["tree"]["top10_hits"] >= m["slack"]["top10_hits"]
        res.update(metrics=m, tree_minus_slack_spearman_95ci=ci, success=bool(ok),
                   verdict="confirmed" if ok else "not confirmed")
    with open(os.path.join(pb.HERE, "predict_confirm_results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()

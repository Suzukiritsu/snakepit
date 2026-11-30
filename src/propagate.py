#!/usr/bin/env python3
"""Carry records between neighbouring cells by one-vertex moves, to a fixpoint.

From a snakepit S with k components and e edges:
  delete a vertex of induced degree d:    d=0 -> (k-1, e);  d=1 -> (k, e-1);  d=2 -> (k+1, e-2)
  add a vertex u outside S whose chosen neighbours are
      none                                   -> (k+1, e)
      one, of degree <= 1                    -> (k, e+1)
      two, both of degree <= 1, in different components -> (k-1, e+2)
  (any other addition breaks the linear-forest property).
Starting from the benchmark witnesses and our search results, keep the best witness per (n,k) and repeat until
nothing improves. Writes every cell that beats the benchmark to results/propagated_n<N>.jsonl.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "third_party", "Snake-in-the-Box", "Snakepits")


def comps_and_deg(n, s):
    deg = {v: sum(((v ^ (1 << j)) in s) for j in range(n)) for v in s}
    comp, cid = {}, 0
    for v in s:
        if v in comp:
            continue
        stack = [v]
        comp[v] = cid
        while stack:
            a = stack.pop()
            for j in range(n):
                b = a ^ (1 << j)
                if b in s and b not in comp:
                    comp[b] = cid
                    stack.append(b)
        cid += 1
    return comp, deg, cid


def moves(n, s, k, e):
    comp, deg, _ = comps_and_deg(n, s)
    for v in s:
        d = deg[v]
        yield (k - 1, e) if d == 0 else (k, e - 1) if d == 1 else (k + 1, e - 2), s - {v}
    for u in range(1 << n):
        if u in s:
            continue
        nb = [u ^ (1 << j) for j in range(n) if (u ^ (1 << j)) in s]
        if len(nb) == 0:
            yield (k + 1, e), s | {u}
        elif len(nb) == 1 and deg[nb[0]] <= 1:
            yield (k, e + 1), s | {u}
        elif len(nb) == 2 and deg[nb[0]] <= 1 and deg[nb[1]] <= 1 and comp[nb[0]] != comp[nb[1]]:
            yield (k - 1, e + 2), s | {u}


def main(n):
    H = 1 << (n - 1)
    table, best = {}, {}
    for line in open(os.path.join(DATA, "witnesses.jsonl")):
        w = json.loads(line)
        if w["n"] == n:
            table[w["k"]] = w["L"]
            best[w["k"]] = (w["L"], frozenset(w["vertices"]), w["source"])
    for name in sorted(os.listdir(os.path.join(ROOT, "runs"))):
        if name.startswith("best_n%d" % n) and name.endswith(".jsonl"):
            for line in open(os.path.join(ROOT, "runs", name)):
                w = json.loads(line)
                if w["L"] > best[w["k"]][0]:
                    best[w["k"]] = (w["L"], frozenset(w["vertices"]), w["source"])
    frontier = set(best)
    while frontier:
        new = set()
        for k in sorted(frontier):
            e, s, src = best[k]
            for (k2, e2), s2 in moves(n, set(s), k, e):
                if 1 <= k2 <= H and e2 > best.get(k2, (-1,))[0]:
                    best[k2] = (e2, frozenset(s2), "move from (%d,%d) [%s]" % (n, k, src))
                    new.add(k2)
        frontier = new
    out = os.path.join(ROOT, "runs", "propagated_n%d.jsonl" % n)
    with open(out, "w") as f:
        for k in sorted(best):
            e, s, src = best[k]
            if e > table[k]:
                f.write(json.dumps({"n": n, "k": k, "L": e, "vertices": sorted(s), "source": src}) + "\n")
                print("n=%d k=%d: %d -> %d  (%s)" % (n, k, table[k], e, src))
    print("wrote", out)


if __name__ == "__main__":
    main(int(sys.argv[1]))

#!/usr/bin/env python3
"""Per-cell exact-solver search for Snakepit-in-the-Box records L(n,k).

For each cell (n, k) this builds a CP-SAT model of "a snakepit in Q_n with exactly k components" and maximises the
number of edges, starting from the benchmark's own witness for that cell as a hint and requiring at least the
current record. Every improvement is written immediately (benchmark JSONL format) and every finished cell is
checkpointed, so the run can be stopped and resumed.

Model (vertex v of Q_n is an integer, bit j = coordinate j):
  x_v       = 1 iff v is in the pit
  a_uv,a_vu = orientation of the cube edge {u,v}; exactly one is 1 iff both ends are chosen
  in-degree <= 1 at every vertex, and an integer label t with t_v >= t_u + 1 on every arc u->v.
    A cycle cannot be oriented this way (in-degree <= 1 forces a directed cycle, labels forbid it), and every
    linear forest can (orient each path from one end). So the chosen set induces a forest.
  if x_v = 1 then at most 2 neighbours are chosen (max degree 2)
  every square has at most 3 chosen vertices (implied, helps propagation)
  sum x <= 2^(n-1)  (forest bound, Huang's sensitivity theorem, valid for n >= 4)
  V - E = k         (a forest with V vertices and E edges has V - E components)
Symmetry breaking (valid for every non-empty pit): translate so that vertex 0 is an end of a path (degree <= 1),
and permute coordinates so that its neighbour, if any, is vertex 1. So x_0 = 1 and x_{2^j} = 0 for j >= 1.
"""
import argparse
import json
import os
import sys
import time

from ortools.sat.python import cp_model

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "third_party", "Snake-in-the-Box", "Snakepits")


def load_records(n):
    """Current lower bound and witness for every cell (n, k) of the benchmark."""
    rec = {}
    with open(os.path.join(DATA, "witnesses.jsonl")) as f:
        for line in f:
            w = json.loads(line)
            if w["n"] == n:
                rec[w["k"]] = (w["L"], w["vertices"], w["source"])
    return rec


def pit_structure(n, vs):
    """Adjacency of the induced subgraph, as dict v -> list of chosen neighbours."""
    s = set(vs)
    return {v: [v ^ (1 << j) for j in range(n) if (v ^ (1 << j)) in s] for v in vs}


def normalise(n, vs):
    """Translate and permute coordinates so that vertex 0 is a path end and its neighbour (if any) is 1."""
    adj = pit_structure(n, vs)
    u = min(vs, key=lambda v: (len(adj[v]), v))
    assert len(adj[u]) <= 1
    t = [v ^ u for v in vs]
    if adj[u]:
        j = (adj[u][0] ^ u).bit_length() - 1
        def swap(v):
            b0, bj = v & 1, (v >> j) & 1
            v &= ~1 & ~(1 << j)
            return v | (bj) | (b0 << j)
        t = [swap(v) for v in t]
    return sorted(t)


def orientation_hint(n, vs):
    """Arcs and labels for a known linear forest: orient each path from one end, label by position."""
    adj = pit_structure(n, vs)
    arcs, label, seen = set(), {}, set()
    for start in sorted(vs, key=lambda v: len(adj[v])):
        if start in seen or len(adj[start]) > 1:
            continue
        prev, cur, pos = None, start, 0
        while True:
            seen.add(cur)
            label[cur] = pos
            nxt = [w for w in adj[cur] if w != prev]
            if not nxt:
                break
            arcs.add((cur, nxt[0]))
            prev, cur, pos = cur, nxt[0], pos + 1
    assert seen == set(vs), "hint is not a linear forest"
    return arcs, label


def build(n, k, lower, hint=None):
    N = 1 << n
    m = cp_model.CpModel()
    x = [m.NewBoolVar("x%d" % v) for v in range(N)]
    arc = {}
    for u in range(N):
        for j in range(n):
            v = u ^ (1 << j)
            if u < v:
                a, b = m.NewBoolVar(""), m.NewBoolVar("")
                for z in (a, b):
                    m.AddImplication(z, x[u])
                    m.AddImplication(z, x[v])
                m.AddBoolOr([a, b, x[u].Not(), x[v].Not()])
                m.AddBoolOr([a.Not(), b.Not()])
                arc[(u, v)], arc[(v, u)] = a, b
    t = [m.NewIntVar(0, N // 2, "t%d" % v) for v in range(N)]
    for (u, v), a in arc.items():
        m.Add(t[v] >= t[u] + 1).OnlyEnforceIf(a)
    for v in range(N):
        m.AddAtMostOne([arc[(v ^ (1 << j), v)] for j in range(n)])
        m.Add(sum(x[v ^ (1 << j)] for j in range(n)) <= 2).OnlyEnforceIf(x[v])
    for u in range(N):
        for i in range(n):
            for j in range(i + 1, n):
                if not (u >> i) & 1 and not (u >> j) & 1:
                    m.Add(x[u] + x[u | 1 << i] + x[u | 1 << j] + x[u | 1 << i | 1 << j] <= 3)
    V = sum(x)
    E = sum(arc.values())
    m.Add(V <= N // 2)
    m.Add(V - E == k)
    m.Add(E >= lower)
    m.Add(x[0] == 1)
    for j in range(1, n):
        m.Add(x[1 << j] == 0)
    m.Maximize(E)
    if hint is not None:
        hs = set(hint)
        arcs, label = orientation_hint(n, hint)
        for v in range(N):
            m.AddHint(x[v], v in hs)
            m.AddHint(t[v], label.get(v, 0))
        for (u, v), a in arc.items():
            m.AddHint(a, (u, v) in arcs)
    return m, x


def solve_cell(n, k, lower, hint, seconds, workers, seed):
    m, x = build(n, k, lower, hint)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = seconds
    s.parameters.num_workers = workers
    s.parameters.random_seed = seed
    r = s.Solve(m)
    status = s.StatusName(r)
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        vs = [v for v in range(1 << n) if s.Value(x[v])]
        return status, int(s.ObjectiveValue()), int(s.BestObjectiveBound()), vs, s.WallTime()
    return status, None, int(s.BestObjectiveBound()) if r == cp_model.UNKNOWN else None, None, s.WallTime()


def own_check(n, vs):
    """Quick internal check (verify.py is the independent one): returns (components, edges) or raises."""
    adj = pit_structure(n, vs)
    assert all(len(a) <= 2 for a in adj.values())
    parent = {v: v for v in vs}
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    edges = 0
    for v in vs:
        for w in adj[v]:
            if v < w:
                ra, rb = find(v), find(w)
                assert ra != rb, "cycle"
                parent[ra] = rb
                edges += 1
    return len({find(v) for v in vs}), edges


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--ks", default="", help="comma list or a-b ranges; default all k with a gap to the forest bound")
    ap.add_argument("--seconds", type=float, default=20)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tag", default="pass1")
    args = ap.parse_args()
    n, H = args.n, 1 << (args.n - 1)
    rec = load_records(n)
    os.makedirs(os.path.join(ROOT, "runs"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    state_path = os.path.join(ROOT, "runs", "state_n%d_%s.json" % (n, args.tag))
    best_path = os.path.join(ROOT, "runs", "best_n%d.jsonl" % n)
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    best = {}
    for name in sorted(os.listdir(os.path.join(ROOT, "runs"))):
        if (name.startswith("best_n%d." % n) or name == "propagated_n%d.jsonl" % n):
            for line in open(os.path.join(ROOT, "runs", name)):
                w = json.loads(line)
                if w["L"] > best.get(w["k"], (-1,))[0]:
                    best[w["k"]] = (w["L"], w["vertices"])
    if args.ks:
        ks = []
        for part in args.ks.split(","):
            a, _, b = part.partition("-")
            ks += list(range(int(a), int(b or a) + 1))
    else:
        ks = [k for k in sorted(rec) if max(rec[k][0], best.get(k, (-1,))[0]) + k < H and not (n == 8 and k == 1)]
    for k in ks:
        if str(k) in state:
            continue
        L0, w0, src = rec[k]
        Lb, wb = best.get(k, (L0, w0))
        start = max(L0, Lb)
        hint = normalise(n, wb if Lb >= L0 else w0)
        t0 = time.time()
        status, val, bound, vs, wall = solve_cell(n, k, start, hint, args.seconds, args.workers, args.seed)
        line = {"k": k, "record": L0, "start": start, "status": status, "best": val, "bound": bound,
                "forest_bound": H - k, "seconds": round(wall, 1)}
        if vs is not None:
            c, e = own_check(n, vs)
            assert c == k and e == val, (c, e, k, val)
            if val > Lb:
                w = {"n": n, "k": k, "L": val, "vertices": vs,
                     "source": "cpsat-cell %s (%.0f s, %d workers)" % (args.tag, wall, args.workers)}
                with open(best_path, "a") as f:
                    f.write(json.dumps(w) + "\n")
                best[k] = (val, vs)
        state[str(k)] = line
        with open(state_path + ".tmp", "w") as f:
            json.dump(state, f)
        os.replace(state_path + ".tmp", state_path)
        flag = "IMPROVED" if val is not None and val > L0 else "same"
        print("n=%d k=%d record=%d best=%s bound=%s forest=%d %s %s %.0fs" %
              (n, k, L0, val, bound, H - k, status, flag, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()

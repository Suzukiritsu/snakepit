#!/usr/bin/env python3
r"""Independent checker for upper-bound claims on L(n, k) (Snakepit-in-the-Box).

Written from the definitions in PROBLEM.md alone; it shares no code with src/.

Usage
    bound_check.py CLAIMS.jsonl [--limit SECONDS] [--proved-limit SECONDS] [--workers W]
                   [--no-model-if-proved]
        Each line {"n", "k", "U", ...} claims: no snakepit in Q_n has exactly k
        components and at least U+1 edges. Two independent routes are run:
          route P (proof): the counting argument + Harper's theorem below; pure
                  integer arithmetic, instant; it can only prove, never refute;
          route M (model): the CP-SAT snakepit model below, which can prove
                  (INFEASIBLE) or refute (a witness, re-checked in plain Python).
        Verdict per line:
          CONFIRMED  proved by route P and/or route M (the line says which);
          REFUTED    route M found a snakepit with k components and >= U+1 edges;
          UNKNOWN    neither route settled it within the limit.
        If route M finds a witness while route P "proved" the bound, the line
        also says CONFLICT (that would mean a bug in route P).
    bound_check.py --validate N [--limit SECONDS] [--workers W]
        For every k of row N of the benchmark master table (exact for N <= 6):
          find:    route M finds a snakepit with exactly k components and exactly
                   `lower` edges (only when lower >= 1); re-checked directly;
          upper:   route M proves no snakepit with k components and >= lower+1
                   edges;
          P-upper: (N >= 5) whether route P proves the same bound; P is a
                   sufficient condition only, so "open" is not a failure;
          P-sound: (N >= 5, lower >= 1) route P must NOT prove the false bound
                   "no pit with >= lower edges"; proving it would be a FAIL.
        Prints OK / FAIL / UNKNOWN per test (P-upper prints PROVED / open).
        Also runs the self-tests of the Harper profile used by route P.

Definitions (PROBLEM.md section 1). Vertices of Q_n are the integers 0..2^n-1;
u, v are adjacent iff u XOR v is a power of two. A snakepit is a vertex set S whose
induced subgraph Q_n[S] has maximum degree <= 2 and no cycle (a linear forest).
Components are paths (isolated vertices included), so c(S) = |S| - e(S).

Route P (proof; needs n >= 5)
  Let S be a snakepit in Q_n with c(S) = k and e(S) = E. Let A = S cap Even,
  B = S cap Odd (parity of the number of 1-bits). Q_n is bipartite with these
  classes, so every edge of Q_n[S] joins A and B. For X in a parity class let
  N(X) be the set of vertices (in the other class) adjacent to some vertex of X.
  (P1) E <= 2|A| and E <= 2|B|: each induced edge has one end in B, and each
       vertex of B is the end of at most 2 induced edges (degree <= 2); same for A.
  (P2) |A| + |B| = |S| <= 2^(n-1) (forest bound, Huang, n >= 5), so the smaller
       of A, B, call it X, has |X| <= 2^(n-2).
  (P3) k <= 2^(n-1) - (|N(B)| - |B|), and the same with A, B swapped.
       Proof: N(B) \ A lies in Even \ A, so |A| <= 2^(n-1) - |N(B)| + |N(B) cap A|.
       Every vertex of N(B) cap A is the A-end of at least one induced edge, so
       |N(B) cap A| <= E. Hence k = |A| + |B| - E <= 2^(n-1) - |N(B)| + |B|.
  So if E >= U+1, then X has  floor(U/2)+1 <= |X| <= 2^(n-2)  (P1, P2) and
  |N(X)| - |X| <= 2^(n-1) - k (P3).
  (P4) Harper's vertex-isoperimetric theorem (L. H. Harper, J. Combin. Theory 1
       (1966); see also Bollobas, Combinatorics, section 16): for Y in Q_m,
       |N[Y]| >= |N[C]|, where N[.] is the closed neighbourhood and C is the
       initial segment of length |Y| of the simplicial order (x before y iff
       |x| < |y|, or |x| = |y| and the lowest coordinate where they differ is 1
       in x). Write h_m(s) = |N[C_s]| - s.
  (P5) For X in Odd, deleting the top coordinate maps Odd and Even bijectively
       onto Q_(n-1) and maps N(X) onto N[p(X)] (the neighbour across the top
       coordinate projects to p(x) itself, the others to p(x) XOR e_j). So
       |N(X)| - |X| = |N[p(X)]| - |p(X)| >= h_(n-1)(|X|). For X in Even apply
       the automorphism v -> v XOR 1 first (it swaps the classes).
  Hence: if min{h_(n-1)(s) : floor(U/2)+1 <= s <= 2^(n-2)} > 2^(n-1) - k, no
  snakepit with k components and >= U+1 edges exists. (If floor(U/2)+1 >
  2^(n-2) the range is empty and the conclusion holds by P1 and P2.) The
  argument never uses acyclicity, only degree <= 2 and |S| - e(S) = k.
  Self-tests (run before route P is used): h_m is compared with the exhaustive
  minimum of |N[Y]| - |Y| over ALL subsets Y of Q_m for m <= 4, and for the
  dimension in use h_(n-1)(s) is compared, for s <= 5 (s <= 3 when n >= 9),
  with the exhaustive minimum of |N(X)| - |X| over all X in Odd(Q_n) of size s
  containing vertex 1 (every X can be moved there by an even translation),
  which checks P5 and the small values of h directly in Q_n.

Model (route M; CP-SAT, exact integer logic)
    x_v  in {0,1}   v in S                      (2^n variables)
    y_uv in {0,1}   y_uv = x_u AND x_v          (one per cube edge; three clauses)
    degree:         for every v, sum of y_uv over the n edges at v <= 2
    count:          sum_v x_v - sum_uv y_uv = k
    edges:          sum_uv y_uv >= E_lo  (and <= E_hi when given)
  Why "count" is right: once every degree is <= 2, each component of Q_n[S] is
  a path or a cycle. A path with p vertices has p-1 edges, a cycle with p vertices
  has p edges, so |S| - e(S) = number of PATH components. Hence a 0/1 point of the
  model with no cycle component is exactly a snakepit with k components and the
  required number of edges, and every such snakepit is a point of the model.
  Cycles are excluded by cuts "not every vertex of C is in S" for a cycle C of Q_n.
  Each cut is valid: if S contains all vertices of a cycle C, then Q_n[S] contains
  every edge of C, so Q_n[S] has a cycle and S is not a snakepit. Cuts are added
  (a) up front for every 4-cycle (each 2-dimensional face) and every induced
      6-cycle (a 3-dimensional subcube minus an antipodal pair), and
  (b) lazily: whenever the solver returns a point whose induced subgraph has a
      cycle component C, the cut for C and for each of its 2^n translates C XOR a
      (translates of a cycle are cycles) is added and the model is solved again.
  So INFEASIBLE in any round means no snakepit satisfies the constraints, and a
  point with no cycle component is a snakepit, re-checked by check_pit() below,
  which uses only the pairwise XOR definition. Each round removes at least the
  returned point, so the loop terminates.

Forest bound (optional constraint sum_v x_v <= 2^(n-1)): used only for n >= 5.
  Huang's sensitivity theorem says every induced subgraph of Q_n on 2^(n-1)+1
  vertices has a vertex of degree >= sqrt(n); for n >= 5, sqrt(n) > 2, so a set
  with all induced degrees <= 2 has at most 2^(n-1) vertices. (At n = 4,
  sqrt(4) = 2 is not > 2, and PROBLEM.md says that case is by enumeration, so it
  is not used there.) The constraint is valid for every point with degrees <= 2,
  hence for every snakepit.

Local constraints (on by default; --plain turns them off). Each is valid for
  every snakepit S, so adding them cannot turn a feasible claim infeasible:
  * For every d-dimensional subcube Q' of Q_n with d in {3, 4} and d < n:
      (|S cap Q'|, number of model edges y_uv with u, v in Q') must lie in T_d,
    where T_d = {(|P|, e(P)) : P a snakepit of Q_d} is computed at start-up by
    exhaustive enumeration of all 2^(2^d) subsets of Q_d with check_pit().
    Why valid: the cube edges inside Q' make it a copy of Q_d (coordinates =
    the d free directions); the y_uv inside Q' are exactly the edges of
    Q_n[S cap Q'], which is an induced subgraph of the linear forest Q_n[S],
    hence a linear forest; so S cap Q' is a snakepit of that copy of Q_d.
  * For every d-dimensional subcube with 5 <= d < n: |S cap Q'| <= 2^(d-1)
    (Huang's theorem as above, applied inside Q' to the degree-<=2 set S cap Q').

Symmetry breaking (only when the required edge count E_lo >= 1):
    x_0 = 1, x_1 = 1, x_(2^j) = 0 for j = 1..n-1
  i.e. vertex 0 is an endpoint of a path whose single neighbour in S is vertex 1.
  Argument that no solution class is lost: let S be any snakepit with k
  components and e(S) >= 1. Some component is a path with >= 1 edge; it has an
  endpoint p whose unique neighbour in S is q = p XOR 2^j for some j. The map
  v -> v XOR p is an automorphism of Q_n sending p to 0 and q to 2^j; then the
  coordinate transposition (0 j) is an automorphism fixing 0 and sending 2^j to
  2^0 = 1. The composite image S' is a snakepit with the same number of
  components and edges (automorphisms preserve induced subgraphs), 0 is in S',
  its only neighbour in S' is 1, so x_1 = 1 and x_(2^j) = 0 for j >= 1. Hence if
  any snakepit with the required (k, e) exists, one satisfying the fixings
  exists. With E_lo = 0 (not used for claims) only x_0 = 1 is fixed (translate
  any vertex of a non-empty S to 0); with k = 0 nothing is fixed.
  The cycle cuts are valid for every snakepit, so they combine with this freely.
"""

import argparse
import csv
import json
import os
import sys
import time
from itertools import combinations

from ortools.sat.python import cp_model

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "third_party", "Snake-in-the-Box", "Snakepits", "master_table.csv")


def say(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------------------
# Direct check, from the definition only (pairwise XOR test, no model code).
# ---------------------------------------------------------------------------
def adjacent(u, v):
    d = u ^ v
    return d != 0 and (d & (d - 1)) == 0


def check_pit(n, verts):
    """Return (ok, components, edges, message) for the vertex list `verts`."""
    N = 1 << n
    for v in verts:
        if not isinstance(v, int) or v < 0 or v >= N:
            return False, None, None, f"vertex {v!r} not an integer in [0, {N})"
    if len(set(verts)) != len(verts):
        return False, None, None, "repeated vertex"
    vs = sorted(verts)
    nbr = {v: [] for v in vs}
    edges = 0
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if adjacent(vs[i], vs[j]):
                nbr[vs[i]].append(vs[j])
                nbr[vs[j]].append(vs[i])
                edges += 1
    maxdeg = max((len(a) for a in nbr.values()), default=0)
    if maxdeg > 2:
        return False, None, edges, f"vertex of induced degree {maxdeg}"
    seen = set()
    comps = 0
    for s in vs:
        if s in seen:
            continue
        comps += 1
        stack, cv, ce2 = [s], 0, 0
        seen.add(s)
        while stack:
            a = stack.pop()
            cv += 1
            ce2 += len(nbr[a])
            for b in nbr[a]:
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        if ce2 // 2 != cv - 1:
            return False, comps, edges, f"component through {s} has a cycle ({cv} vertices, {ce2 // 2} edges)"
    return True, comps, edges, "linear forest"


def cycle_components(n, verts):
    """Vertex sets of the cycle components of Q_n[verts] (degrees assumed <= 2)."""
    S = set(verts)
    seen, out = set(), []
    for s in sorted(S):
        if s in seen:
            continue
        comp, stack, ce2 = [], [s], 0
        seen.add(s)
        while stack:
            a = stack.pop()
            comp.append(a)
            for j in range(n):
                b = a ^ (1 << j)
                if b in S:
                    ce2 += 1
                    if b not in seen:
                        seen.add(b)
                        stack.append(b)
        if ce2 // 2 == len(comp):
            out.append(frozenset(comp))
    return out


# ---------------------------------------------------------------------------
# Cycle cuts.
# ---------------------------------------------------------------------------
def short_cycles(n):
    """All 4-cycles (2-faces) and induced 6-cycles (3-subcube minus antipodal pair)."""
    N = 1 << n
    cyc = set()
    for v in range(N):
        for i in range(n):
            for j in range(i + 1, n):
                bi, bj = 1 << i, 1 << j
                cyc.add(frozenset((v, v ^ bi, v ^ bi ^ bj, v ^ bj)))
    for i in range(n):
        for j in range(i + 1, n):
            for l in range(j + 1, n):
                m = (1 << i) | (1 << j) | (1 << l)
                for base in range(N):
                    if base & m:
                        continue
                    cube = [base | (a & m) for a in range(N) if (a & ~m) == 0]
                    for a in cube:
                        b = a ^ m
                        if a < b:
                            cyc.add(frozenset(w for w in cube if w != a and w != b))
    return cyc


def translates(n, C):
    return {frozenset(v ^ a for v in C) for a in range(1 << n)}


# ---------------------------------------------------------------------------
# Local tables (exhaustive enumeration in small cubes).
# ---------------------------------------------------------------------------
_TABLES = {}


def pit_table(d):
    """Sorted list of (size, edges) over ALL snakepits of Q_d, by enumerating every subset."""
    if d not in _TABLES:
        N = 1 << d
        T = set()
        for mask in range(1 << N):
            vs = [v for v in range(N) if (mask >> v) & 1]
            ok, c, e, _ = check_pit(d, vs)
            if ok:
                T.add((len(vs), e))
        _TABLES[d] = sorted(T)
    return _TABLES[d]


def subcubes(n, d):
    """Yield (dirs, vertex list) for every d-dimensional subcube of Q_n."""
    for dirs in combinations(range(n), d):
        m = sum(1 << j for j in dirs)
        subs = [sum(((a >> i) & 1) << dirs[i] for i in range(d)) for a in range(1 << d)]
        for base in range(1 << n):
            if base & m:
                continue
            yield dirs, [base | t for t in subs]


# ---------------------------------------------------------------------------
# Model.
# ---------------------------------------------------------------------------
def build(n, k, E_lo, E_hi, cuts, symmetry=True, local=True):
    N = 1 << n
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f"x{v}") for v in range(N)]
    y = {}
    for u in range(N):
        for j in range(n):
            v = u ^ (1 << j)
            if u < v:
                b = m.NewBoolVar(f"y{u}_{v}")
                m.AddImplication(b, x[u])
                m.AddImplication(b, x[v])
                m.AddBoolOr([x[u].Not(), x[v].Not(), b])
                y[(u, v)] = b
    for v in range(N):
        m.Add(sum(y[(min(v, v ^ (1 << j)), max(v, v ^ (1 << j)))] for j in range(n)) <= 2)
    sx = sum(x)
    sy = sum(y.values())
    m.Add(sx - sy == k)
    m.Add(sy >= E_lo)
    if E_hi is not None:
        m.Add(sy <= E_hi)
    if n >= 5:
        m.Add(sx <= 1 << (n - 1))
    for C in cuts:
        m.Add(sum(x[v] for v in C) <= len(C) - 1)
    if local:
        for d in (3, 4):
            if d >= n:
                continue
            T = pit_table(d)
            for dirs, verts in subcubes(n, d):
                inner = [y[(u, u ^ (1 << j))] for u in verts for j in dirs if u < u ^ (1 << j)]
                assert len(inner) == d << (d - 1)
                vv = m.NewIntVar(0, 1 << d, "")
                ee = m.NewIntVar(0, len(inner), "")
                m.Add(vv == sum(x[v] for v in verts))
                m.Add(ee == sum(inner))
                m.AddAllowedAssignments([vv, ee], T)
        for d in range(5, n):
            for dirs, verts in subcubes(n, d):
                m.Add(sum(x[v] for v in verts) <= 1 << (d - 1))
    if symmetry and k >= 1:
        if E_lo >= 1:
            m.Add(x[0] == 1)
            m.Add(x[1] == 1)
            for j in range(1, n):
                m.Add(x[1 << j] == 0)
        else:
            m.Add(x[0] == 1)
    return m, x


def decide(n, k, E_lo, E_hi, limit, workers=2, seed=0, local=True):
    """Is there a snakepit in Q_n with exactly k components and E_lo <= e <= E_hi?

    Returns (status, pit, info): status in {"NONE", "FOUND", "UNKNOWN"}.
    """
    t0 = time.time()
    cuts = short_cycles(n) if n >= 2 else set()
    rounds = 0
    while True:
        rounds += 1
        left = limit - (time.time() - t0)
        if left <= 0.5:
            return "UNKNOWN", None, f"rounds={rounds - 1} cuts={len(cuts)}"
        model, x = build(n, k, E_lo, E_hi, cuts, local=local)
        s = cp_model.CpSolver()
        s.parameters.max_time_in_seconds = left
        s.parameters.num_workers = workers
        s.parameters.random_seed = seed
        st = s.Solve(model)
        if st == cp_model.INFEASIBLE:
            return "NONE", None, f"rounds={rounds} cuts={len(cuts)}"
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return "UNKNOWN", None, f"rounds={rounds} cuts={len(cuts)} status={s.StatusName(st)}"
        S = [v for v in range(1 << n) if s.Value(x[v])]
        ok, c, e, msg = check_pit(n, S)
        if ok:
            if c != k or e < E_lo or (E_hi is not None and e > E_hi):
                raise RuntimeError(f"encoding bug: model point is a pit with c={c}, e={e}, wanted k={k}, e in [{E_lo},{E_hi}]")
            return "FOUND", S, f"rounds={rounds} cuts={len(cuts)}"
        cyc = cycle_components(n, S)
        if not cyc:
            raise RuntimeError(f"encoding bug: model point is not a pit ({msg}) and has no cycle component")
        for C in cyc:
            cuts |= translates(n, C)

# ---------------------------------------------------------------------------
# Route P: Harper profile and the counting argument.
# ---------------------------------------------------------------------------
_HARPER = {}


def popcount(v):
    return bin(v).count("1")


def harper_profile(m):
    """h[s] = |N[C_s]| - s for the initial segments C_s of the simplicial order on Q_m."""
    if m not in _HARPER:
        order = sorted(range(1 << m), key=lambda v: (popcount(v), [-((v >> i) & 1) for i in range(m)]))
        covered, h = set(), [0]
        for s, v in enumerate(order, 1):
            covered.add(v)
            covered.update(v ^ (1 << j) for j in range(m))
            h.append(len(covered) - s)
        _HARPER[m] = h
    return _HARPER[m]


_SELFTESTED = set()


def harper_selftest(n):
    """Abort unless the Harper profile matches exhaustive minima (see docstring)."""
    if n in _SELFTESTED:
        return
    for m in range(1, 5):
        N = 1 << m
        ball = [(1 << v) | sum(1 << (v ^ (1 << j)) for j in range(m)) for v in range(N)]
        best = [None] * (N + 1)
        for mask in range(1 << N):
            nb, size, mm, v = 0, 0, mask, 0
            while mm:
                if mm & 1:
                    nb |= ball[v]
                    size += 1
                mm >>= 1
                v += 1
            b = popcount(nb) - size
            if best[size] is None or b < best[size]:
                best[size] = b
        if best != harper_profile(m):
            raise SystemExit(f"Harper self-test FAILED for m={m}: exhaustive {best} vs order {harper_profile(m)}")
    h = harper_profile(n - 1)
    N = 1 << n
    odd = [v for v in range(N) if popcount(v) % 2 == 1]
    nbr = {v: sum(1 << (v ^ (1 << j)) for j in range(n)) for v in odd}
    others = [v for v in odd if v != 1]
    smax = 5 if n <= 8 else 3
    for s in range(1, smax + 1):
        best = None
        for rest in combinations(others, s - 1):
            nb = nbr[1]
            for v in rest:
                nb |= nbr[v]
            b = popcount(nb) - s
            if best is None or b < best:
                best = b
        if best != h[s]:
            raise SystemExit(f"Harper self-test FAILED in Q_{n}, s={s}: exhaustive {best} vs h_{n - 1}({s})={h[s]}")
    _SELFTESTED.add(n)
    say(f"# Harper self-test passed: m<=4 exhaustive; Q_{n} odd sets of size <= {smax}: "
        f"h_{n - 1}(1..{smax}) = {h[1:smax + 1]}")


def route_p(n, k, U):
    """Return (proved: bool, detail) for the claim 'no pit with k components and >= U+1 edges'."""
    if n < 5:
        return False, "route P needs n >= 5"
    harper_selftest(n)
    s_lo, s_hi, t = U // 2 + 1, 1 << (n - 2), (1 << (n - 1)) - k
    if s_lo > s_hi:
        return True, f"|X| >= {s_lo} > 2^(n-2) impossible"
    h = harper_profile(n - 1)
    worst = min(h[s] for s in range(s_lo, s_hi + 1))
    arg = min(range(s_lo, s_hi + 1), key=lambda s: h[s])
    if worst > t:
        return True, f"min h_{n - 1}(s) over s in [{s_lo},{s_hi}] = {worst} (at s={arg}) > 2^(n-1)-k = {t}"
    return False, f"h_{n - 1}({arg}) = {worst} <= 2^(n-1)-k = {t}"


# ---------------------------------------------------------------------------
# Drivers.
# ---------------------------------------------------------------------------
def run_claims(path, limit, local=True, model_if_proved=True, workers=2, proved_limit=None):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    say(f"# claims file {path}: {len(rows)} claims, route M limit {limit} s each, workers={workers}, local={local}, "
        f"model run even when P proves: {model_if_proved}, route M limit when P proves: {proved_limit}")
    tally = {"CONFIRMED": 0, "REFUTED": 0, "UNKNOWN": 0}
    for r in rows:
        n, k, U = int(r["n"]), int(r["k"]), int(r["U"])
        t = time.time()
        p_ok, p_info = route_p(n, k, U)
        tp = time.time() - t
        st, pit, info = ("SKIPPED", None, "")
        tm = 0.0
        if model_if_proved or not p_ok:
            t = time.time()
            lim = proved_limit if (p_ok and proved_limit is not None) else limit
            st, pit, info = decide(n, k, U + 1, None, lim, local=local, workers=workers)
            tm = time.time() - t
        if st == "FOUND":
            verdict = "REFUTED" + (" CONFLICT(route P had proved it)" if p_ok else "")
            tally["REFUTED"] += 1
        elif p_ok or st == "NONE":
            routes = "+".join(r_ for r_, ok in (("P", p_ok), ("M", st == "NONE")) if ok)
            verdict = f"CONFIRMED by {routes}"
            tally["CONFIRMED"] += 1
        else:
            verdict = "UNKNOWN"
            tally["UNKNOWN"] += 1
        m_word = {"NONE": "proved", "FOUND": "witness", "UNKNOWN": "timeout", "SKIPPED": "skipped"}[st]
        say(f"n={n} k={k} U={U} {verdict} | P: {'proved' if p_ok else 'open'} {tp:.1f}s ({p_info}) "
            f"| M: {m_word} {tm:.1f}s [{info}]")
        if pit is not None:
            ok, c, e, msg = check_pit(n, pit)
            say(f"  witness vertices={pit}")
            say(f"  direct check: ok={ok} components={c} edges={e} ({msg}); claim U={U}")
    say(f"# summary: {tally}")


def run_validate(N, limit, local=True, workers=2):
    rows = []
    with open(TABLE) as f:
        for r in csv.DictReader(f):
            if int(r["n"]) == N:
                rows.append((int(r["k"]), int(r["lower"])))
    rows.sort()
    say(f"# validate n={N}: {len(rows)} rows from master_table.csv, limit {limit} s per test, workers={workers}, local={local}")
    tally = {"OK": 0, "FAIL": 0, "UNKNOWN": 0}
    fails = []
    p_proved = 0
    for k, lower in rows:
        if lower >= 1:
            t = time.time()
            st, pit, info = decide(N, k, lower, lower, limit, local=local, workers=workers)
            dt = time.time() - t
            if st == "FOUND":
                ok, c, e, msg = check_pit(N, pit)
                res = "OK" if (ok and c == k and e == lower) else "FAIL"
                extra = f"direct check ok={ok} c={c} e={e}"
            elif st == "NONE":
                res, extra = "FAIL", "model says none exists"
            else:
                res, extra = "UNKNOWN", ""
            tally[res] += 1
            if res == "FAIL":
                fails.append(f"n={N} k={k} find e={lower}: {extra}")
            say(f"n={N} k={k} find e={lower}: {res} {dt:.1f}s [{info}] {extra}")
        t = time.time()
        st, pit, info = decide(N, k, lower + 1, None, limit, local=local, workers=workers)
        dt = time.time() - t
        extra = ""
        if st == "NONE":
            res = "OK"
        elif st == "FOUND":
            ok, c, e, msg = check_pit(N, pit)
            res = "FAIL"
            extra = f"found pit with c={c} e={e} ok={ok}: {pit}"
        else:
            res = "UNKNOWN"
        tally[res] += 1
        if res == "FAIL":
            fails.append(f"n={N} k={k} upper e>={lower + 1}: {extra}")
        say(f"n={N} k={k} upper e>={lower + 1}: {res} {dt:.1f}s [{info}] {extra}")
        if N >= 5:
            p_ok, p_info = route_p(N, k, lower)
            say(f"n={N} k={k} P-upper e>={lower + 1}: {'PROVED' if p_ok else 'open'} ({p_info})")
            if p_ok:
                p_proved += 1
            if lower >= 1:
                q_ok, q_info = route_p(N, k, lower - 1)
                res = "FAIL" if q_ok else "OK"
                tally[res] += 1
                if res == "FAIL":
                    fails.append(f"n={N} k={k} P-sound: route P proved the false bound e<={lower - 1}")
                say(f"n={N} k={k} P-sound e>={lower}: {res} ({q_info})")
    say(f"# summary n={N}: {tally}; route P proved {p_proved} of the {len(rows)} true bounds")
    for f_ in fails:
        say(f"# FAIL {f_}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("claims", nargs="?")
    ap.add_argument("--validate", type=int)
    ap.add_argument("--limit", type=float, default=1800.0)
    ap.add_argument("--plain", action="store_true", help="omit the local subcube constraints")
    ap.add_argument("--workers", type=int, default=2, help="CP-SAT threads (default 2)")
    ap.add_argument("--proved-limit", type=float, default=None,
                    help="route M time limit for claims that route P already proves (default: --limit)")
    ap.add_argument("--no-model-if-proved", action="store_true",
                    help="skip route M for claims that route P already proves")
    a = ap.parse_args()
    if a.validate is not None:
        run_validate(a.validate, a.limit, local=not a.plain, workers=a.workers)
    elif a.claims:
        run_claims(a.claims, a.limit, local=not a.plain, model_if_proved=not a.no_model_if_proved,
                   workers=a.workers, proved_limit=a.proved_limit)
    else:
        ap.error("give CLAIMS.jsonl or --validate N")


if __name__ == "__main__":
    main()

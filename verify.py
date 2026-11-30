#!/usr/bin/env python3
"""Independent checker for snakepit witnesses in the hypercube Q_n (exact integer logic only).

Usage: python3 verify.py FILE.jsonl [FILE2.jsonl ...] [--table PATH]

Definitions (PROBLEM.md section 1): vertices of Q_n are integers in [0, 2^n); u, v are adjacent
iff u XOR v is a power of two. A snakepit is a vertex set whose induced subgraph has every
degree <= 2 and no cycle (a linear forest; isolated vertices count as components).

Exit code 0 iff every witness line is valid, 1 otherwise.
"""
import csv
import json
import os
import sys

DEFAULT_TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "third_party", "Snake-in-the-Box", "Snakepits", "master_table.csv")
MAX_N = 24  # sanity limit on n so that 2^n arithmetic and the edge scan stay small


def is_int(x):
    """True iff x is an int and not a bool (bool is a subclass of int in Python)."""
    return isinstance(x, int) and not isinstance(x, bool)


def load_table(path):
    """Read master_table.csv into {(n, k): (lower, source)}; None if the file is missing."""
    if not os.path.isfile(path):
        return None
    table = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            table[(int(row["n"]), int(row["k"]))] = (int(row["lower"]), row["source"])
    return table


def check_vertex_list(n, vs, name):
    """Return a list of problems: vs must be a list of distinct ints (not bools) in [0, 2^n)."""
    if not isinstance(vs, list):
        return ["%s is not a list" % name]
    bad = [v for v in vs if not is_int(v)]
    if bad:
        return ["%s has non-integer entries (e.g. %r)" % (name, bad[0])]
    out = [v for v in vs if not 0 <= v < (1 << n)]
    if out:
        return ["%s has vertex %d outside [0, 2^%d)" % (name, out[0], n)]
    if len(set(vs)) != len(vs):
        return ["%s has duplicate vertices" % name]
    return []


def induced_edges(n, vs):
    """All edges {u, v} (u < v) of Q_n with both ends in vs: u XOR v is a single power of two."""
    s = set(vs)
    return [(u, u ^ (1 << j)) for u in vs for j in range(n)
            if (u ^ (1 << j)) in s and u < (u ^ (1 << j))]


def snakepit_stats(n, vs):
    """Test the snakepit definition on a valid vertex list.

    Returns (problems, components, edges): problems lists a degree > 2 vertex and/or a cycle
    (found directly by union-find: an edge whose ends are already connected closes a cycle).
    """
    edges = induced_edges(n, vs)
    deg = {v: 0 for v in vs}
    parent = {v: v for v in vs}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    cyclic = False
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
        ru, rv = find(u), find(v)
        if ru == rv:
            cyclic = True
        else:
            parent[ru] = rv
    problems = []
    high = sorted(v for v, d in deg.items() if d > 2)
    if high:
        problems.append("vertex %d has induced degree %d > 2" % (high[0], deg[high[0]]))
    if cyclic:
        problems.append("induced subgraph contains a cycle")
    comps = len({find(v) for v in vs})
    return problems, comps, len(edges)


def check_pit(n, vs, name):
    """Full snakepit check of one vertex set: returns (problems, components, edges)."""
    probs = check_vertex_list(n, vs, name)
    if probs:
        return probs, None, None
    probs, comps, edges = snakepit_stats(n, vs)
    probs = ["%s: %s" % (name, p) for p in probs]
    if n >= 4 and len(vs) > (1 << (n - 1)):
        probs.append("INTERNAL ERROR: %s has %d > 2^(n-1) vertices, contradicting the forest bound"
                     % (name, len(vs)))
    return probs, comps, edges


def require_keys(obj, spec):
    """Check obj is a dict with the keys in spec {key: predicate}; return a list of problems."""
    if not isinstance(obj, dict):
        return ["line is not a JSON object"]
    probs = []
    for key, (pred, desc) in spec.items():
        if key not in obj:
            probs.append("missing key '%s'" % key)
        elif not pred(obj[key]):
            probs.append("key '%s' must be %s (got %r)" % (key, desc, obj[key]))
    return probs


def verify_single(w, table):
    """Check a single-snakepit line: components == k, edges == L; then compare with the table."""
    spec = {"n": (lambda x: is_int(x) and 1 <= x <= MAX_N, "an int in [1, %d]" % MAX_N),
            "k": (is_int, "an int"), "L": (is_int, "an int"),
            "vertices": (lambda x: isinstance(x, list), "a list"),
            "source": (lambda x: isinstance(x, str), "a string")}
    probs = require_keys(w, spec)
    if probs:
        return False, "; ".join(probs)
    n, k, L = w["n"], w["k"], w["L"]
    probs, comps, edges = check_pit(n, w["vertices"], "vertices")
    if comps is not None:
        if comps != k:
            probs.append("claimed k=%d but induced subgraph has %d components" % (k, comps))
        if edges != L:
            probs.append("claimed L=%d but induced subgraph has %d edges" % (L, edges))
        if n >= 4 and L + k > (1 << (n - 1)):
            probs.append("INTERNAL ERROR: L+k=%d > 2^(n-1)=%d contradicts the forest bound"
                         % (L + k, 1 << (n - 1)))
    if probs:
        return False, "INVALID: " + "; ".join(probs)
    return True, "valid n=%d k=%d L=%d %s" % (n, k, L, compare(n, k, L, table))


def compare(n, k, L, table):
    """Compare L with the table cell (n, k): IMPROVES / EQUALS / BELOW, plus exactness remark."""
    exact = " [exact by forest bound]" if n >= 4 and L + k == (1 << (n - 1)) else ""
    if table is None:
        return "table comparison skipped (no table)" + exact
    if (n, k) not in table:
        return "no table cell for (n=%d, k=%d)" % (n, k) + exact
    lower, src = table[(n, k)]
    word = "IMPROVES" if L > lower else "EQUALS" if L == lower else "BELOW"
    return "%s table value %d (source: %s)%s" % (word, lower, src, exact)


def verify_pair(w):
    """Check a pair line: A and B are snakepits, disjoint, with eA and eB edges."""
    spec = {"n": (lambda x: is_int(x) and 1 <= x <= MAX_N, "an int in [1, %d]" % MAX_N),
            "pair": (lambda x: x is True, "true"),
            "A": (lambda x: isinstance(x, list), "a list"), "B": (lambda x: isinstance(x, list), "a list"),
            "eA": (is_int, "an int"), "eB": (is_int, "an int"),
            "source": (lambda x: isinstance(x, str), "a string")}
    probs = require_keys(w, spec)
    if probs:
        return False, "; ".join(probs)
    n = w["n"]
    pa, _, ea = check_pit(n, w["A"], "A")
    pb, _, eb = check_pit(n, w["B"], "B")
    probs = pa + pb
    if ea is not None and ea != w["eA"]:
        probs.append("claimed eA=%d but A has %d edges" % (w["eA"], ea))
    if eb is not None and eb != w["eB"]:
        probs.append("claimed eB=%d but B has %d edges" % (w["eB"], eb))
    if ea is not None and eb is not None:
        common = set(w["A"]) & set(w["B"])
        if common:
            probs.append("A and B share vertex %d" % min(common))
    if probs:
        return False, "INVALID: " + "; ".join(probs)
    total = w["eA"] + w["eB"]
    if n >= 5:
        base = 26 * (1 << (n - 5))
        cmp_ = "EXCEEDS" if total > base else "EQUALS" if total == base else "BELOW"
        rel = "%s product value 26*2^(n-5)=%d" % (cmp_, base)
    else:
        rel = "no product value for n<5"
    return True, "valid pair n=%d eA+eB=%d %s" % (n, total, rel)


def verify_line(w, table):
    """Dispatch on the line type: pair lines have the key 'pair', everything else is single."""
    if isinstance(w, dict) and "pair" in w:
        return verify_pair(w)
    return verify_single(w, table)


def main(argv):
    """Parse arguments, verify every line of every file, print a summary, return the exit code."""
    files, table_path, i = [], DEFAULT_TABLE, 0
    while i < len(argv):
        if argv[i] == "--table" and i + 1 < len(argv):
            table_path, i = argv[i + 1], i + 2
        else:
            files.append(argv[i])
            i += 1
    if not files:
        print(__doc__)
        return 1
    table = load_table(table_path)
    if table is None:
        print("note: table %s not found; comparison skipped" % table_path)
    total = good = 0
    tally = {}
    for path in files:
        with open(path) as f:
            for num, line in enumerate(f, 1):
                if not line.strip():
                    continue
                total += 1
                try:
                    ok, msg = verify_line(json.loads(line), table)
                except ValueError as e:
                    ok, msg = False, "INVALID: not valid JSON (%s)" % e
                good += ok
                if ok:
                    tag = next((t for t in ("IMPROVES", "EQUALS", "BELOW", "EXCEEDS") if t in msg), "other")
                    tally[tag] = tally.get(tag, 0) + 1
                print("%s:%d %s" % (path, num, msg))
    print("SUMMARY: %d lines, %d valid, %d invalid; %s" %
          (total, good, total - good, ", ".join("%s=%d" % kv for kv in sorted(tally.items())) or "no valid"))
    return 0 if good == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

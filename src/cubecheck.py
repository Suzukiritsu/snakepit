#!/usr/bin/env python3
"""Check that a set of cubes (partial assignments of vertices) partitions the whole space: every full assignment
satisfies exactly one cube. Recursive split on a vertex fixed by the first cube; a cube not fixing that vertex goes to
both halves. Also reports the total measure sum 2^-|cube| (must be 1).

  cubecheck.py LEAVES.jsonl [...]   (all leaves of one (n, k, E) instance, after any re-splitting)
"""
import json
import sys
from fractions import Fraction


def partition_ok(cubes):
    # cubes: list of dicts {vertex: 0|1}
    stack = [cubes]
    while stack:
        cs = stack.pop()
        if not cs:
            return False, "gap"
        empties = [c for c in cs if not c]
        if empties:
            if len(cs) == 1:
                continue
            return False, "overlap"
        v = next(iter(cs[0]))
        for b in (0, 1):
            side = []
            for c in cs:
                if v in c:
                    if c[v] == b:
                        d = dict(c)
                        del d[v]
                        side.append(d)
                else:
                    side.append(c)
            stack.append(side)
    return True, "ok"


def main():
    rows = []
    for p in sys.argv[1:]:
        rows += [json.loads(l) for l in open(p)]
    keys = {(r["n"], r["k"], r["E"]) for r in rows}
    assert len(keys) == 1, keys
    cubes = []
    for r in rows:
        d = {}
        for v, b in r["cube"]:
            assert d.get(v, b) == b, ("contradictory cube", r["id"])
            d[v] = b
        cubes.append(d)
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids), "duplicate ids"
    measure = sum(Fraction(1, 2 ** len(c)) for c in cubes)
    ok, why = partition_ok([dict(c) for c in cubes])
    print("%s: %d cubes, measure %s, partition %s" % (keys.pop(), len(cubes), measure, why))
    sys.exit(0 if ok and measure == 1 else 1)


if __name__ == "__main__":
    main()

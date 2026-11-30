#!/usr/bin/env python3
"""Coverage check for a cube2.py split: (1) the level-1 cases list every integer value of (c_0, e(A)): c_0 = 0..T and
c_0 >= T+1, and for each c_0 = t, e(A) = 0..L and e(A) >= L+1 (T, L read from the file and checked against the formula's
values); (2) inside each level-1 case the vertex cubes partition all assignments (cubecheck.partition_ok).

  cubecheck2.py SPLIT.jsonl
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cubecheck import partition_ok  # noqa: E402

LAMBDA = {4: 7, 5: 13, 6: 26, 7: 52}
rows = [json.loads(l) for l in open(sys.argv[1])]
n, k, E = rows[0]["n"], rows[0]["k"], rows[0]["E"]
assert all((r["n"], r["k"], r["E"]) == (n, k, E) for r in rows)
assert len({r["id"] for r in rows}) == len(rows), "duplicate ids"
T, L = ((1 << (n - 1)) - k) // n, LAMBDA[n - 1]
groups = collections.defaultdict(list)
for r in rows:
    groups[(str(r["t"]), str(r["a"]))].append({v: b for v, b in r["cube"]})
want = {(str(t), str(a)) for t in range(T + 1) for a in list(range(L + 1)) + ["ge%d" % (L + 1)]}
want.add(("ge%d" % (T + 1), "None"))
missing, extra = want - set(groups), set(groups) - want
bad = [g for g, cs in groups.items() if not partition_ok([dict(c) for c in cs])[0]]
print("n=%d k=%d E=%d: %d level-1 cases (missing %d, extra %d), %d leaves, %d cases whose vertex cubes fail to partition"
      % (n, k, E, len(groups), len(missing), len(extra), len(rows), len(bad)))
sys.exit(0 if not missing and not extra and not bad else 1)

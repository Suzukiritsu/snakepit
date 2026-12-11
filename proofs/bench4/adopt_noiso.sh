#!/bin/bash
# Switch every not-yet-started k = 2..20 production task to config noiso (v3 plus the no-isolated-vertex clauses).
# Run only after the paired k = 3 test has passed (Zefan, 11 Dec 01:26 UTC: "更快就用", conditional on that test).
# Running and finished tasks are left alone: bench4.sh reads its task line when the task starts, so rewriting the
# lines of pending tasks (atomically) changes only those tasks. Each task file is backed up first.
cd ~/snakepit || exit 1
set -e
for f in cell_bound4.py bench4.py; do cp srcx/$f src/$f.tmp && mv src/$f.tmp src/$f; done
md5sum src/cell_bound4.py srcx/cell_bound4.py src/bench4.py srcx/bench4.py
while read -r job tf; do
  [ -f "$tf.v3bak" ] || cp "$tf" "$tf.v3bak"
  squeue -j "$job" -h -r -t PD -o '%K' > "/tmp/qz_pd_$job.txt"
  venv/bin/python - "$tf" "/tmp/qz_pd_$job.txt" <<'PEOF'
import os
import re
import sys

tf, pd = sys.argv[1], sys.argv[2]
pend = {int(l) for l in open(pd) if l.strip()}
lines = open(tf).read().split("\n")
n = 0
for i, l in enumerate(lines):
    p = l.split(" ")
    if i in pend and len(p) >= 7 and p[2] == "v3" and re.match(r"n8k(0[2-9]|1[0-9]|20)\.", p[1]):
        p[2] = "noiso"
        p[6] = p[6].replace("_v3_kissat404", "_noiso_kissat404")
        lines[i] = " ".join(p)
        n += 1
with open(tf + ".tmp", "w") as f:
    f.write("\n".join(lines))
os.replace(tf + ".tmp", tf)
print(tf, "pending", len(pend), "switched", n, flush=True)
PEOF
done <<'LEOF'
335874451 q8x_lo1_first10.txt
335873413 q8x_lo1.txt
335874498 q8x_lo1_large.txt
335873426 q8x_lo2.txt
335873427 q8x_b12.txt
335873318 q8x_a.txt
335872521 q8t_kissat.txt
LEOF

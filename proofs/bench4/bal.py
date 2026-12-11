#!/usr/bin/env python3
"""Keep this probe's use of one Fab partition at <= CAP cores while queued work remains.

Every 5 minutes: count the slots my jobs in PARTITION have committed (running tasks, plus pending tasks their own
array throttle lets start); if no other user's job is pending in PARTITION, give the free slots to the array jobs
listed in PRIO_FILE (highest priority first) by raising their ArrayTaskThrottle, releasing a held job once it gets
slots. It never lowers a throttle and never cancels anything. One balancer per partition, each a 1-core spot job:
  sbatch -p smallspot -c 1 --mem-per-cpu 1G --requeue -J bal -o logs/bal_%j.out --wrap "python3 -u bal.py smallspot 128 bal_prio.txt"
Jobs given to a balancer must be submitted to that partition alone (-p smallspot or -p largespot).
"""
import datetime
import re
import subprocess
import sys
import time

PART = sys.argv[1] if len(sys.argv) > 1 else "smallspot"
CAP = int(sys.argv[2]) if len(sys.argv) > 2 else 128
PRIO_FILE = sys.argv[3] if len(sys.argv) > 3 else "bal_prio.txt"   # one array job id per line, highest first


def sh(*a):
    return subprocess.run(list(a), capture_output=True, text=True).stdout


def my_jobs():
    d = {}
    for line in sh("squeue", "-u", "qiz9", "-h", "-r", "-p", PART, "-o", "%F %T %M %r").splitlines():
        p = line.split()
        if len(p) < 3:
            continue
        e = d.setdefault(p[0], {"run": 0, "pend": 0, "held": 0})
        held = "held" in " ".join(p[3:]).lower()
        if p[1] in ("RUNNING", "CONFIGURING") or p[1] == "COMPLETING" and p[2] != "0:00":
            e["run"] += 1                       # a requeued task sits in COMPLETING at 0:00 with no node; not counted
        elif p[1] == "PENDING":
            e["pend"] += 1
            if held:
                e["held"] += 1
    return d


def throttle(j):
    m = re.search(r"ArrayTaskThrottle=(\d+)", sh("scontrol", "show", "job", j))
    return int(m.group(1)) if m else 0          # 0 = no throttle


def tick():
    d = my_jobs()
    others = sum(1 for u in sh("squeue", "-h", "-p", PART, "-t", "PD", "-o", "%u").split()
                 if u != "qiz9")
    com = {}
    for j, e in d.items():
        t = throttle(j)
        avail = e["pend"] - e["held"]
        com[j] = e["run"] + (avail if t == 0 else min(avail, max(0, t - e["run"])))
    free = CAP - sum(com.values())
    now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    acts = []
    if others == 0 and free > 0:
        try:
            prio = [l.split()[0] for l in open(PRIO_FILE) if l.strip() and not l.startswith("#")]
        except OSError:
            prio = []
        for j in prio:
            if free <= 0:
                break
            e = d.get(j)
            if not e or e["pend"] == 0:
                continue
            extra = e["pend"] - (com[j] - e["run"])     # pending tasks not yet allowed to start
            give = min(free, extra)
            if give <= 0:
                continue
            sh("scontrol", "update", "JobId=" + j, "ArrayTaskThrottle=%d" % (com[j] + give))
            if e["held"]:
                sh("scontrol", "release", j)
            acts.append("%s+%d->%d" % (j, give, com[j] + give))
            free -= give
    print(now, PART, "committed", CAP - free if acts else sum(com.values()), "others_pending", others, " ".join(acts),
          flush=True)


if __name__ == "__main__":
    while True:
        try:
            tick()
        except Exception as ex:                      # keep going on a transient squeue/scontrol failure
            print("error", ex, flush=True)
        time.sleep(300)

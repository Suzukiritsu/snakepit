#!/usr/bin/env python3
"""Progress of the cube-and-conquer run: per instance, open cubes, cubes solved, results, time per cube.
Run from ~/snakepit on Fab: venv/bin/python src/fabstat.py"""
import collections
import glob
import json
import os
import statistics

opens = {}
for f in glob.glob("cubes/*.jsonl"):
    inst = os.path.basename(f)[:-6]
    opens[inst] = sum(1 for line in open(f) if '"status": "open"' in line)
per = collections.defaultdict(dict)
for f in glob.glob("results/*.jsonl"):
    inst = os.path.basename(f).rsplit("_p", 1)[0]
    for line in open(f):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        per[inst][r["id"]] = r
allsec = []
for inst in sorted(opens):
    rs = list(per[inst].values())
    c = collections.Counter(r["result"] for r in rs)
    secs = [r["seconds"] for r in rs]
    allsec += secs
    extra = "mean %.0fs median %.0fs max %.0fs" % (statistics.mean(secs), statistics.median(secs), max(secs)) if secs else ""
    print("%-8s open %4d solved %4d %s %s" % (inst, opens[inst], len(rs), dict(c), extra))
    for r in rs:
        if r["result"] == "SAT":
            print("   SAT!", r["id"], "witness_ok", r.get("witness_ok"))
if allsec:
    print("all: %d cubes solved, %.1f core-hours so far, mean %.0fs" % (len(allsec), sum(allsec) / 3600, statistics.mean(allsec)))

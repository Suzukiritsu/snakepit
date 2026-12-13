"""Summarise a solver output file: counts of SAT / UNSAT / LIMIT and time per instance.

Usage: python3 summarize.py OUT [OUT ...]
"""
import sys

for fn in sys.argv[1:]:
    counts, times = {}, []
    for line in open(fn):
        t = line.split()
        if not t:
            continue
        counts[t[0]] = counts.get(t[0], 0) + 1
        times.append(float(t[-1]))
    n = len(times)
    print("%s: %d lines, %s, mean %.4f s, max %.4f s" % (
        fn, n, ", ".join("%s %d" % kv for kv in sorted(counts.items())),
        sum(times) / n if n else 0.0, max(times) if times else 0.0))

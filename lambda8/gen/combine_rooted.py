#!/usr/bin/env python3
"""Combine the raw lines of rooted labcount pieces: labelled(v,k) = tuples * sum_R sets/R.

  combine_rooted.py FILE...      prints "v V k K labelled N" per (v,k)
"""
import sys
from fractions import Fraction

acc = {}
tuples = None
for path in sys.argv[1:]:
    for line in open(path):
        f = line.split()
        if f and f[0] == "raw":
            v, k, r, sets, t = int(f[2]), int(f[4]), int(f[6]), int(f[8]), int(f[10])
            tuples = t if tuples is None else tuples
            assert t == tuples
            acc[(v, k)] = acc.get((v, k), Fraction(0)) + Fraction(sets, r)
for (v, k) in sorted(acc):
    x = acc[(v, k)] * tuples
    if x.denominator != 1:
        print(f"v {v} k {k} NOT AN INTEGER {x}")
    else:
        print(f"v {v} k {k} labelled {x.numerator}")

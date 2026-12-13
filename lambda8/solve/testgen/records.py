"""Positive controls from the record witnesses of n = 8, k = 8..23: for every coordinate j with c_j <= floor(L/8)
and every half A with v(A) >= v(other) (ties: both), the instance (A, K = k, E0 = L, Cmax = floor(L/8))."""
import json, sys
# usage: records.py PATH/TO/Snake-in-the-Box/Snakepits/witnesses.jsonl > tests/records.txt
W=sys.argv[1]
for l in open(W):
    d=json.loads(l)
    if d["n"]!=8 or not 8<=d["k"]<=23: continue
    k,L,F=d["k"],d["L"],set(d["vertices"])
    cm=L//8
    for j in range(8):
        c=sum(1 for x in F if not x>>j&1 and (x|1<<j) in F)
        if c>cm: continue
        lo=(1<<j)-1
        halves=[[((x&lo)|((x>>(j+1))<<j)) for x in F if (x>>j&1)==s] for s in (0,1)]
        for s in (0,1):
            A=halves[s]; B=halves[1-s]
            if len(A)<len(B): continue
            m=0
            for x in A: m|=1<<x
            print("%032x %d %d %d" % (m,k,L,cm))

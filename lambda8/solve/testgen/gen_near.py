"""Instances close to known solutions, for cross-checking UNSAT answers against brute force.

Usage: python3 gen_near.py INSTANCES OUTPUTS SEED COUNT
For random SAT lines of OUTPUTS (answers to INSTANCES), the mask is replaced by
M' = (B minus r vertices of B) plus (r + s) other vertices, with s in 0..3, so |M'| = N + s and
brute force needs at most C(N+3, 3) subsets. Cmax is sometimes lowered by one.
Output lines: hexA hexM K E0 Cmax.
"""
import random
import sys


def parse(h):
    H, L = int(h[:16], 16), int(h[16:], 16)
    return {i for i in range(64) if L >> i & 1} | {i + 64 for i in range(64) if H >> i & 1}


def hexset(S):
    H = sum(1 << (v - 64) for v in S if v >= 64)
    L = sum(1 << v for v in S if v < 64)
    return "%016x%016x" % (H, L)


def main():
    inst = [l.split() for l in open(sys.argv[1])]
    outs = [l.split() for l in open(sys.argv[2])]
    rng = random.Random(int(sys.argv[3]))
    count = int(sys.argv[4])
    sat = [i for i, o in enumerate(outs) if o and o[0] == "SAT"]
    for _ in range(count):
        i = rng.choice(sat)
        r = inst[i]
        A = parse(r[0])
        K, E0, C = (int(x) for x in r[-3:])
        B = [int(x) for x in outs[i][1:-1]]
        X = len(A & set(B))
        rm = rng.randrange(0, min(6, len(B)) + 1)
        s = rng.randrange(0, 4)
        keep = set(rng.sample(B, len(B) - rm))
        others = [v for v in range(128) if v not in keep]
        M = keep | set(rng.sample(others, rm + s))
        Cm = C if rng.random() < 0.6 else max(0, X - rng.choice([0, 1]))
        print(hexset(A), hexset(M), K, E0, Cm)


main()

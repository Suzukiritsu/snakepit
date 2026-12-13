#!/usr/bin/env python3
"""Compare `gen canon` with the brute-force reference `canontest`.

  check_canon.py all4
  check_canon.py rand N COUNT SEED
"""
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "gen")
REF = os.path.join(HERE, "canontest")


def gen_canon(hexes):
    out = subprocess.run([GEN, "canon"], input="\n".join(hexes) + "\n",
                         capture_output=True, text=True, check=True).stdout.split("\n")
    return [line.split()[0] for line in out if line.strip()]


def main():
    mode = sys.argv[1]
    if mode == "all4":
        rows = [l.split() for l in subprocess.run([REF, "all4"], capture_output=True, text=True,
                                                   check=True).stdout.splitlines()]
        cf = gen_canon([r[0] for r in rows])
        bad = sum(1 for r, c in zip(rows, cf) if c != r[1])
        orbit_canon = {}
        canon_orbit = {}
        clash = 0
        for r, c in zip(rows, cf):
            o = r[2]
            if orbit_canon.setdefault(o, c) != c:
                clash += 1
            if canon_orbit.setdefault(c, o) != o:
                clash += 1
        print(f"Q4 all {len(rows)} subsets: canon != brute-force min image: {bad}; "
              f"orbits {len(orbit_canon)}, distinct canonical forms {len(canon_orbit)}, "
              f"orbit/canon disagreements {clash}")
        return 0 if bad == 0 and clash == 0 else 1
    if mode == "rand":
        n, count, seed = sys.argv[2], sys.argv[3], sys.argv[4]
        rows = [l.split() for l in subprocess.run([REF, "rand", n, count, seed], capture_output=True,
                                                   text=True, check=True).stdout.splitlines()]
        cS = gen_canon([r[0] for r in rows])
        cG = gen_canon([r[1] for r in rows])
        cT = gen_canon([r[3] for r in rows])
        bad_bf = sum(1 for r, a in zip(rows, cS) if a != r[2])
        bad_inv = sum(1 for a, b in zip(cS, cG) if a != b)
        bad_orb = sum(1 for r, a, t in zip(rows, cS, cT) if (a == t) != (r[4] == "1"))
        n_eq = sum(1 for r in rows if r[4] == "1")
        print(f"Q{n} {len(rows)} random sets (seed {seed}): canon != brute-force min: {bad_bf}; "
              f"canon(S) != canon(gS): {bad_inv}; "
              f"[canon(S)==canon(T)] != [T in orbit of S]: {bad_orb} "
              f"({n_eq} pairs equivalent, {len(rows) - n_eq} not)")
        return 0 if bad_bf == 0 and bad_inv == 0 and bad_orb == 0 else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())

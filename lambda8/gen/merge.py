#!/usr/bin/env python3
"""Merge the pieces written by run_pieces.sh.

  merge.py DIR M

Writes DIR/classes.txt (all classes, sorted), DIR/counts.txt (classes and labelled sets per
(v,k)), and checks that no canonical form occurs twice and that the line counts agree with
the per-piece counts.
"""
import os
import sys
from collections import Counter


def main():
    d, m = sys.argv[1], int(sys.argv[2])
    classes = Counter()
    labelled = Counter()
    lines = []
    cpu = 0.0
    nodes = 0
    wall = 0
    for i in range(m):
        if not os.path.exists(f"{d}/piece_{i}.done"):
            print(f"piece {i} missing")
            return 1
        wall += int(open(f"{d}/piece_{i}.done").read())
        for line in open(f"{d}/piece_{i}.err"):
            f = line.split()
            if len(f) >= 9 and f[1] == "v":
                classes[(int(f[2]), int(f[4]))] += int(f[6])
                labelled[(int(f[2]), int(f[4]))] += int(f[8])
            elif len(f) >= 8 and f[1] == "total":
                nodes += int(f[4])
                cpu += float(f[6])
        lines.extend(l.rstrip("\n") for l in open(f"{d}/piece_{i}.out") if l.strip())
    lines.sort()
    forms = [l.split()[0] for l in lines]
    dup = len(forms) - len(set(forms))
    vk_lines = Counter((int(l.split()[1]), int(l.split()[2])) for l in lines)
    with open(f"{d}/classes.txt", "w") as fp:
        fp.write("\n".join(lines) + ("\n" if lines else ""))
    with open(f"{d}/counts.txt", "w") as fp:
        fp.write("# v k classes labelled\n")
        for key in sorted(classes):
            fp.write(f"{key[0]} {key[1]} {classes[key]} {labelled[key]}\n")
        fp.write(f"# total {sum(classes.values())} classes; {nodes} search nodes; "
                 f"{cpu:.1f} s cpu; {wall} s wall; {m} pieces\n")
    ok = dup == 0 and vk_lines == classes
    print(f"{d}: {len(lines)} classes, duplicates {dup}, "
          f"line counts agree with piece counts: {vk_lines == classes}, cpu {cpu:.1f} s, wall {wall} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

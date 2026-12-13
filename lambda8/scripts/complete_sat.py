"""Completion test with the main repo's SAT encoding (src/cell_bound.py, function build, used without its symmetry
breaking): is there a snakepit F in Q8 with exactly K components and at least E0 edges whose lower half (vertices
0..127, coordinate 7 = 0) is exactly A, with at most CMAX cross edges u -- u+128? UNSAT means A has no completion.
usage: complete_sat.py PATH/TO/cell_bound.py HEX K E0 CMAX [solver]; prints "SAT b1 b2 ... time" or "UNSAT time"."""
import sys, time
src = open(sys.argv[1]).read()
sym = "    cls += [[x[0]], [x[1]]] + [[-x[1 << j]] for j in range(1, n)]\n"
assert src.count(sym) == 1
ns = {"__name__": "cell_bound"}
exec(compile(src.replace(sym, ""), "cell_bound.py", "exec"), ns)
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
h, K, E0, CM = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
solver = sys.argv[6] if len(sys.argv) > 6 else "cadical153"
Hi, Lo = int(h[:16], 16), int(h[16:], 16)
A = {i for i in range(128) if (Lo >> i & 1 if i < 64 else Hi >> (i - 64) & 1)}
t0 = time.time()
x, cls = ns["build"](8, K, E0, lex=False)
top = max(abs(l) for c in cls for l in c)
cls += [[x[u]] if u in A else [-x[u]] for u in range(128)]
enc = CardEnc.atmost(lits=[x[u + 128] for u in sorted(A)], bound=CM, top_id=top, encoding=EncType.kmtotalizer)
cls += enc.clauses
with Solver(name=solver, bootstrap_with=cls) as s:
    if s.solve():
        m = set(l for l in s.get_model() if l > 0)
        print("SAT", " ".join(str(u - 128) for u in range(128, 256) if x[u] in m), "%.1f" % (time.time() - t0))
    else:
        print("UNSAT %.1f" % (time.time() - t0))

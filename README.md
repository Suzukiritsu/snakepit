# Snakepits in Q8 and Q9

Work on the snakepit table in *New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction* by Orland,
Fagan, Tarquini, Passaro, Manko, Heyes, Gruen, Butbaia, Tan and Gukov
([arXiv:2607.15270](https://arxiv.org/abs/2607.15270), v3; data in
[Math-AI-Caltech/Snake-in-the-Box](https://github.com/Math-AI-Caltech/Snake-in-the-Box)).

A snakepit in the hypercube $Q_n$ is a set of vertices whose induced subgraph is a disjoint union of paths.
$L(n,k)$ is the most edges a snakepit with $k$ components can have, and $\Lambda(n)=\max_k L(n,k)$.

## $\Lambda(8)=104$

No snakepit in $Q_8$ has more than 104 edges. The table already has one with 104, so $\Lambda(8)=104$, and the
product snakepits are optimal in $Q_8$. Together with the paper's bound $D(n)\le 2\Lambda(n)$ on two disjoint
snakepits, this gives $D(8)=208$, so $Q_8$ cannot beat the density $13/32$ (the paper's Proposition 1 and
Appendix D.3).

The snake case $k=1$ is the known maximum of 98, and the paper's forest bound handles $k\ge 24$. For the cases in
between, the proof cuts a hypothetical 105-edge snakepit along its least-used coordinate, as the paper does for $Q_7$
in Appendix D, but keeps the half with more vertices instead of the half with more edges. That is the split Östergård
and Pettersson use in their proof that the longest snake in $Q_8$ has 98 edges. The kept half is a snakepit in $Q_7$
with at least $(105+k)/2$ vertices and at most $k+6$ components.

Up to symmetry there are about 44 million such halves. I listed all of them, and none extends to a 105-edge snakepit.
That took about 900 core-hours on LSE's cluster. Then I did both steps again with other programs, which took about
3,100 more core-hours and gave the same answer ([`lambda8/second_check.md`](lambda8/second_check.md) says what the
two runs share). As a check on the listing, it also reproduces the paper's
$L(7,k)$ for $k\le 16$, which with the forest bound gives $\Lambda(7)=52$ again.

The argument is in [`lambda8/reduction.pdf`](lambda8/reduction.pdf), and the programs, run summaries and how to
rerun everything are in [`lambda8/`](lambda8/). The case $k=20$ takes a few seconds on a laptop:

```
cd lambda8
mkdir -p bin && cc -O3 -o bin/gen gen/gen.c && cc -O2 -o bin/solve solve/solve.c
bin/gen enum7 63 4 26 -W parents.txt && bin/gen enum7 63 4 26 -L parents.txt > classes.txt
awk '{print $1, 20, 105, 13}' classes.txt | bin/solve      # 16 lines "UNSAT time"
```

Every $k\ge 15$ takes a few minutes at most. The smaller ones need a cluster.

## Other results

**Better lower bounds.** I found snakepits beating the table in 36 cells of $Q_8$ and 120 cells of $Q_9$, by 107 and
722 edges in total. The biggest gains are $+6$ in $Q_8$ (for example $L(8,81)\ge 36$, was 30) and $+14$ in $Q_9$ (for
example $L(9,159)\ge 80$, was 66). All of these are
cells the table had filled from a neighbouring cell by a small move, such as deleting a vertex. None of the cells the
paper computed directly improved. Each new snakepit came either from an exact CP-SAT model of its cell, started from
the table's own witness, or from a new snakepit in a neighbouring cell by adding or deleting a vertex. The list, with old and new values, is [`results/table.md`](results/table.md).

**The tail of every row is exact.** For every $n\ge 5$ the last $\binom{n-1}{2}$ entries of row $n$ are exact. With
$g(0)=0$ and $g(j)=\binom{n-1}{2}-\binom{n-j}{2}+n-j$ for $1\le j\le n-3$, we have $L(n,k)=2j$ whenever
$g(j)\le 2^{n-1}-k<g(j+1)$ and $0\le j\le n-4$. For $n=8,9$ this settles 47 entries the table gave only as lower
bounds ($108\le k\le 127$ in $Q_8$ and $229\le k\le 255$ in $Q_9$). The lower bound
is the table's own star construction; the new part is the matching upper bound, a counting argument on the smaller
parity class combined with Harper's vertex-isoperimetric theorem. The proof is
[`proofs/tail/tail_every_n.pdf`](proofs/tail/tail_every_n.pdf). For $112\le k\le 127$ in $Q_8$ a SAT solver
also proved the bounds (`src/cell_bound.py`, checked against the exact rows $n=4,5,6$).

**$L(8,22)\le 104$ and $L(8,23)\le 104$ by SAT.** Before the argument above, I proved these two cases by splitting
along the least-used coordinate. Each combination of edge, vertex and cross-edge counts that the split allows is one
sub-case (260 for $k=22$, 91 for $k=23$), and Glucose 4.2 showed each one infeasible, the slowest in 3.3 hours.
CaDiCaL 1.5.3, on the encoding without the symmetry constraints, proved all 351 again. The SAT encoding has exact
acyclicity (each vertex is a path end or points to a neighbour of lower level), bounds on subcubes from the exact
small values, and a lex-leader constraint for symmetry. These two cases are now covered by $\Lambda(8)=104$.

## What didn't work

The same SAT route stalls for few components. Of 100 random sub-cases with $2\le k\le 21$, each given 4 hours, 59
didn't finish, and none of 150 twelve-hour runs for $k=2,3,4$ finished. It also can't re-prove the paper's
$L(7,4)\le 52$ quickly: 38 of its 68 sub-cases hit a two-hour limit (`proofs/results/v3_n7_k4_*`). That is why I switched to the heavy half.

I also tried predicting which sub-cases are hard from counts known before solving. The linear fit I had named as the
main model in the protocol failed by its own rule. A small decision tree, fixed in advance, ranked 244 later sub-cases with $13\le k\le 18$ by solve time with Spearman correlation 0.87, but it is
untested for small $k$, where it would matter. The test as I first registered it couldn't be scored, because every
sub-case with $k\le 4$ ran out of time, so this number leaves those out. An earlier analysis ([`analysis/hardness.py`](analysis/hardness.py)) found that Glucose, and CaDiCaL on an encoding
without the symmetry constraints, rank the same sub-cases very differently (Spearman $-0.18$), so I think a learned way
to split would have to be trained with the solver in the loop. Details are in
[`analysis/predict_baseline.md`](analysis/predict_baseline.md) and the list of dead ends in
[`analysis/did_not_work.md`](analysis/did_not_work.md).

## Checking the other results

The lower-bound and tail checks read the table from the source repository and need only Python's standard library.
Clone it once (about 45 MB):

```
git clone https://github.com/Math-AI-Caltech/Snake-in-the-Box third_party/Snake-in-the-Box
```

or pass `--table PATH` to its `Snakepits/master_table.csv`. Then:

- lower bounds: `python3 verify.py results/improved_n8.jsonl results/improved_n9.jsonl` checks each vertex list
  directly and compares it with the table
- tail values: `python3 src/tail_bound.py`, plus `python3 proofs/tail/check.py` and
  `cc -O2 proofs/tail/q5brute.c -o q5brute && ./q5brute` (all 64,233,113 snakepits of $Q_5$)
- $k=22,23$ (needs PySAT): `src/cube3.py` lists the sub-cases, `src/cubecheck3.py` lists them again independently,
  and `src/conquer3.py` solves them; every solver log is in `proofs/`.

## How this was done

I did this with Claude Code. It wrote and ran the code, and the mathematics came out of working on it together. For
example, it was in our discussions that I came across Östergård and Pettersson's heavy-half theorem from their $Q_8$
snake proof, which we then applied to snakepits for $\Lambda(8)=104$. The tail theorem came out of the
same work: the counting argument turned up while we were cross-checking the solver's bounds.

## References

- P. Orland et al., New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction, arXiv:2607.15270 (2026).
- P. R. J. Östergård and V. H. Pettersson, Exhaustive search for snake-in-the-box codes, Graphs Combin. 31 (2015) 1019–1028.
- P. R. J. Östergård and V. H. Pettersson, On the maximum length of coil-in-the-box codes in dimension 8, Discrete Appl. Math. 179 (2014) 193–200.
- L. H. Harper, Optimal numberings and isoperimetric problems on graphs, J. Combin. Theory 1 (1966) 385–393.

# Snakepit-in-the-Box: new records and exact values in Q8 and Q9

This repository extends the Snakepit-in-the-Box table of Orland, Fagan, Tarquini, Passaro, Manko, Heyes, Gruen,
Butbaia, Tan and Gukov, *New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction*
([arXiv:2607.15270](https://arxiv.org/abs/2607.15270), v3: Section 3, Section 7 and Appendix D; data in
[Math-AI-Caltech/Snake-in-the-Box](https://github.com/Math-AI-Caltech/Snake-in-the-Box), `Snakepits/`).

A *snakepit* in the hypercube $Q_n$ is a set of vertices whose induced subgraph is a linear forest (every vertex has
induced degree at most 2 and there is no cycle). $L(n,k)$ is the largest number of edges of a snakepit with exactly $k$
components, and $\Lambda(n)=\max_k L(n,k)$. The table gives $\Lambda(n)$ exactly for $n\le 7$ and lower bounds for
$n=8,9$; its central asymptotic question is whether a disjoint pair in some $Q_a$ beats density $13/32$, and the first
open case, $Q_8$, needs $\Lambda(8)\ge 105$.

## $\Lambda(8)=104$

Every snakepit in $Q_8$ has at most 104 edges, so $\Lambda(8)=104$. With $D(n)$ the most edges of two vertex-disjoint
snakepits in $Q_n$, the paper's limit density is $\rho=\sup_a D(a)/2^{a+1}\ge13/32$ (Proposition 1), and its bound
$D(n)\le2\Lambda(n)$ now gives $D(8)\le208$; products of the $Q_5$ pair give $D(8)\ge208$ (Appendix D.3). So $D(8)=208$
and $D(8)/2^9=13/32$: $Q_8$, the first open case of the paper's question whether a pair beats $13/32$, does not.
The proof is in `lambda8/`. $L(8,1)=98$ is the snake-in-the-box maximum, and the paper's forest bound $L(8,k)+k\le128$
(Appendix D.1) settles $k\ge24$, so $2\le k\le23$ remain. Split a hypothetical 105-edge snakepit with $k$ components along
its least-used coordinate and keep the half with more vertices, as Östergård and Pettersson do for snakes (Theorem 2 of
their snake paper, taken from their coil-in-the-box paper); the paper's Appendix D.2 splits $Q_7$ along a least-used
coordinate too, but keeps the layer with more edges. The heavier half is a snakepit in $Q_7$ with at least
$\lceil(105+k)/2\rceil$ vertices and at most $k+6$ components (`lambda8/reduction.pdf`). For $2\le k\le23$ the heavy
halves were listed up to symmetry, 44.2 million classes in all (17.4 million for $k=2$, 26.8 million for $3\le k\le23$),
and none completes to a 105-edge snakepit of $Q_8$ (`lambda8/first_pass.md`, `lambda8/second_check.md`). The listing program also reproduces the paper's $L(7,k)$ for $k\le16$;
with the forest bound for $k\ge17$ this gives $\Lambda(7)=52$.

**Second check.** A second program redid the completion search (whether a heavy half completes to a 105-edge snakepit) and the listing of the heavy halves, for every $k$, with the same result. Three instances on which the second completion program reached its node limit were decided UNSAT by a third program, the SAT encoding of `src/cell_bound.py`.

One window ($k=20$, 16 classes) takes about a minute on a laptop:

```
cd lambda8
cc -O3 -o gen gen/gen.c && cc -O2 -o solve solve/solve.c
./gen enum7 63 4 26 -W parents.txt && ./gen enum7 63 4 26 -L parents.txt > classes.txt
awk '{print $1, 20, 105, 13}' classes.txt | ./solve      # 16 lines "UNSAT time"
```

**For anyone using the table as a benchmark for search methods.** The entries proved exact below (the last
$\binom{n-1}{2}$ of every row) are ground truth:
a learned construction can be scored against the true optimum there, not only against the previous record. Every
entry improved here was one the table had derived from a neighbouring cell by an elementary move, so those entries
are easy targets and say little about a method's strength. And the split-and-SAT route to $\Lambda(8)=104$ (result 3) is a
concrete case split of about 34,300 SAT sub-cases with very uneven solve times, a natural test for learned branching and splitting.

## Results

**1. New lower bounds.** We found snakepits with more edges than the table for 36 cells $L(8,k)$ and 120 cells
$L(9,k)$ (total gain 107 and 722 edges). The largest gains are $+6$ in $Q_8$ (e.g. $L(8,81)\ge 36$, previously 30) and
$+14$ in $Q_9$ (e.g. $L(9,159)\ge 80$, previously 66). Every improved cell is one whose previous value the table had
derived from a neighbouring cell by an elementary move (cut, delete isolated vertex, free vertex); none of the cells
computed directly in the paper was improved.

| $n$ | improved cells ($k$) | file |
|---|---|---|
| 8 | 37–40, 53–58, 71–93, 99, 101, 102 | `results/improved_n8.jsonl` |
| 9 | 70–82, 102–121, 136–222 | `results/improved_n9.jsonl` |

The full list (previous value and its source in the table, new value, gain) is `results/table.md`.

**2. Exact values in the tail of the table, in every dimension.** For every $n\ge5$ the last $\binom{n-1}{2}$ entries
of row $n$ are exact. Put $g(0)=0$ and $g(j)=\binom{n-1}{2}-\binom{n-j}{2}+n-j$ for $1\le j\le n-3$; then
$L(n,k)=2j$ whenever $g(j)\le 2^{n-1}-k<g(j+1)$, for $0\le j\le n-4$. For $n=8,9$ this makes 47 entries exact that the
table gave as lower bounds ($108\le k\le 127$ in $Q_8$, $229\le k\le 255$ in $Q_9$). The upper bound is a counting
argument: split the pit into its even- and odd-weight vertices; since $Q_n$ is bipartite and degrees are at most 2,
the smaller side $X$ has at least $e/2$ vertices; its neighbourhood lies in the other parity class, which the pit
already fills up to the forest bound, so $k\le 2^{n-1}-(|N(X)|-|X|)$; Harper's vertex-isoperimetric theorem bounds
$|N(X)|-|X|$ from below, and a double-counting estimate shows the bound is never weaker than $g(j+1)$ in this range.
The lower bound is the table's own star construction (source `star m=j` in row 9 of `master_table.csv`): $j$ vertices
of weight 1, each with two private neighbours, plus every even vertex not adjacent to them; deleting isolated vertices
reaches every $k$ in between. The new part is the matching upper bound. The proof is `proofs/tail/tail_every_n.pdf`; `src/tail_bound.py` evaluates the
bound for $n=8,9$, `proofs/tail/check.py` checks the lemmas and the construction numerically, and
`proofs/tail/q5brute.c` enumerates all 64,233,113 snakepits of $Q_5$ as an independent check. For $112\le k\le 127$
the $Q_8$ bounds were also proved by a SAT solver (`src/cell_bound.py`), validated against the exact rows $n=4,5,6$.

**3. Splitting and SAT for $k=22,23$.** Since $L(8,1)=98$ and $L(8,k)\le 128-k$ (the paper's forest bound),
$\Lambda(8)=104$ is equivalent to $L(8,k)\le 104$ for $k=2,\dots,23$; the section at the top proves this for every $k$.
Before that, splitting and SAT proved it for the two largest values of $k$: $L(8,22)\le 104$ and $L(8,23)\le 104$
(no snakepit in $Q_8$ with 22 or 23 components has 105 edges). The proof splits along the least-used coordinate, as
the paper does for $Q_7$: with $c_0$ the number of edges along that coordinate, $e = e(A)+e(B)+c_0$, the two halves
are snakepits of $Q_7$, $k=k_A+k_B-c_0$, every cross edge ends at path ends on both sides ($c_0\le 2k_A, 2k_B$), and
$e(A)\le L(7,k_A)$, which the split bounds by the paper's exact values $L(7,1),\dots,L(7,8)$ and, for $k_A\ge 9$,
by $\min(52, 64-k_A)$ (from $\Lambda(7)=52$ and the forest bound). Every integer combination of
$(e, c_0, |A|, e(A), |B|, e(B))$ allowed by these relations is one sub-case (260 for $k=22$, 91 for $k=23$), and each
was shown infeasible by a SAT solver (Glucose 4.2, one core per sub-case; the slowest took 3.3 hours).
A second solver (CaDiCaL 1.5.3, on the encoding without the symmetry constraints) re-proved all 351 sub-cases.
The same pipeline does not yet re-prove the paper's $L(7,4)\le 52$ quickly: of its 68 sub-cases, 30 were proved and
38 reached a two-hour limit (`proofs/results/v3_n7_k4_*`).

This route does not reach small $k$. Of a uniform random sample of 100 of the 34,321 sub-cases for $k=2,\dots,21$, each
given 4 hours on one core, 41 were proved infeasible and 59 reached the limit. For $k=2,3,4$, 150 sub-cases (40, 75
and 35) each ran for 12 hours on one core with Kissat, and none finished.

**4. Which sub-cases are hard?** Two analyses were each fixed in a committed protocol before the solve times they
use were examined.

The first (`analysis/hardness.py`, commit 55e88c8; data `analysis/subcase_times.csv`) covers the 451 Glucose sub-cases
above (all of $k=22$ and $23$, and the sample) and 13 counts known before solving: $k$; the components, edges and
vertices in each half; the cross edges $c_0$; and how far each half is from the $Q_7$ bound used in the split.
Hardness is the solve time, a time-out ranking slowest. Its answer was mostly negative.
- Pooled over all 451, the counts that track time best are the number of unused vertices in half $A$ (Spearman
  $+0.60$) and the distance of half $A$ from the $Q_7$ bound ($+0.52$): sub-cases with more room are slower. But this
  mostly separates the tight $k=22, 23$ sub-cases from the sample.
- A rule "slow (at least 10 minutes) if and only if one count passes a threshold", fitted on one part and tested on the
  other, does not beat predicting "slow" every time. Fitted on $k=22$ and tested on $k=23$ plus the sample, it is right
  42% of the time against 79% for the trivial rule; fitted the other way round, it ties the trivial rule (53%). A
  depth-2 decision tree is right 45% of the time against 79% one way, and 60% against 53% the other way: a small gain
  in one direction only.
- The second solver setup (CaDiCaL, without the symmetry constraints) ranks the sub-cases differently: on the 351
  sub-cases of $k=22, 23$, the Spearman correlation between the Glucose and CaDiCaL times is $-0.18$; for example, two
  sub-cases that Glucose solved in 5 and 7 minutes took CaDiCaL more than two hours.

The second (`analysis/predict_baseline.md`, protocol `analysis/predict_baseline_protocol.md`) uses the later
sub-cases of the split-and-SAT route, solved with Kissat 4.0.4 and times cut off at 2 hours, and asks whether counts
known before solving rank solve times on values of $k$ the fit has not seen. On the 373 sub-cases run by 11 Dec
(114 of them not finished in 2 hours), almost all with $17\le k\le21$, a depth-3 decision tree fitted with one $k$ left out at a time put 53 of the 68 slowest in its slowest
group, against 26 for ranking by slack (how far the two halves are from the $Q_7$ bound); its first question is
whether a half uses all 64 vertices it may. The linear fit that the protocol named as the primary model beat slack on
rank correlation but not on the slowest 10%, so by the rule fixed in advance it failed. Frozen and scored on 386
sub-cases solved later, the tree ranked the 244 with $13\le k\le18$ with Spearman 0.87, against 0.06 for slack, and
found 18 of the 34 slowest, against 9. As registered, that test could not be scored, because all 142 new sub-cases
with $k=2,3,4$ ran past 2 hours; it passes with those groups left out (amendment 3 of the protocol). For $k\le9$ no
half uses all 64 vertices, and almost no sub-case with $k\le12$ finished in 2 hours, so the order there is untested.

So, with one solver and encoding, a few counts per sub-case rank the sub-cases solved so far ($13\le k\le21$), but
not yet where the route is hardest. Since the ranking changed with the solver and the encoding in the first analysis
(and the jobs ran on several CPU types of a shared cluster, so small time differences are noise), a policy that learns
how to split would need to be trained with the solver in the loop rather than against a fixed difficulty score.

## How to check

The first two checks read the table from the source repository and use the Python standard library only. Either clone
it once (about 45 MB):

```
git clone https://github.com/Math-AI-Caltech/Snake-in-the-Box third_party/Snake-in-the-Box
```

or pass `--table PATH` to its `Snakepits/master_table.csv`.

- New lower bounds: `python3 verify.py results/improved_n8.jsonl results/improved_n9.jsonl` (it checks each vertex
  list directly and compares with the table).
- Exact tail values: `python3 src/tail_bound.py` (includes a brute-force self-check of the isoperimetric function in
  small dimensions). For every dimension, the proof is `proofs/tail/tail_every_n.pdf`; its numerical checks are
  `python3 proofs/tail/check.py` and `cc -O2 proofs/tail/q5brute.c -o q5brute && ./q5brute`.
- $L(8,22)\le 104$ and $L(8,23)\le 104$: `src/cube3.py` lists the sub-cases, `src/cubecheck3.py` re-derives the list independently,
  `src/conquer3.py` solves them (PySAT); the solver log of every sub-case is in `proofs/`.

## Methods

- **Lower bounds.** For each cell, an exact CP-SAT model of "a snakepit with exactly $k$ components" maximises the
  number of edges, starting from the table's own witness (orientation and integer labels make the forest condition
  exact). New pits are carried to neighbouring cells by adding or deleting one vertex.
- **Upper bounds.** A SAT encoding with exact acyclicity (each vertex is a path end or points to a neighbour of lower
  level), subcube bounds from the exact small values, sorted direction counts and a translation lex-leader
  constraint for symmetry, and the split described above.

## Tools

The code was written and run with an AI coding agent (Claude Code). I chose the problem and the approaches for the solver and
search work, and checked those results. The tail result came from the agents: the counting argument was
proposed while cross-checking the solver's bounds, the closed form for every dimension was found from the table, and
its proof was written by an agent and checked by a second agent and by the scripts in `proofs/tail/`.
Three pieces of the proof of $\Lambda(8)=104$ were proposed by agents: applying Östergård and Pettersson's
heavy-half theorem (their Theorem 2, for snakes) to snakepits, the lemma that a snakepit with more than 104 edges can
be cut down to one with exactly 105 and the same number of components, and the extension of the heavy-layer bound
(Proposition 6 of `lambda8/reduction.pdf`) to any number of components.

## References

- P. Orland et al., New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction, arXiv:2607.15270 (2026).
- P. R. J. Östergård and V. H. Pettersson, On the maximum length of coil-in-the-box codes in dimension 8, Discrete Appl. Math. 179 (2014) 193–200.
- P. R. J. Östergård and V. H. Pettersson, Exhaustive search for snake-in-the-box codes, Graphs Combin. 31 (2015) 1019–1028.
- L. H. Harper, Optimal numberings and isoperimetric problems on graphs, J. Combin. Theory 1 (1966) 385–393.
- H. Huang, Induced subgraphs of hypercubes and a proof of the Sensitivity Conjecture, Ann. of Math. 190 (2019).

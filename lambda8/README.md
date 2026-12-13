# $\Lambda(8)=104$

**Claim.** Every snakepit in $Q_8$ has at most 104 edges. The table already has one with 104 edges ($k=8$, in `Snakepits/witnesses.jsonl` of Math-AI-Caltech/Snake-in-the-Box), so $\Lambda(8)=104$. Let $D(n)$ be the most edges of two vertex-disjoint snakepits in $Q_n$. The paper's bound $D(n)\le2\Lambda(n)$ gives $D(8)\le208$, and its products of the $Q_5$ pair give $D(8)\ge208$ (Proposition 1 and Appendix D.3), so $D(8)=208$ and $D(8)/2^9=13/32$. Since the paper's limit density is $\rho=\sup_a D(a)/2^{a+1}\ge13/32$, no disjoint pair in $Q_8$ improves it: $Q_8$, the first open case of the paper's question whether a pair beats $13/32$, does not.

$L(8,1)=98$ is the snake-in-the-box maximum (Östergård and Pettersson), and $L(8,k)\le 128-k\le104$ for $k\ge24$ by the paper's forest bound $L(n,k)+k\le2^{n-1}$ (Orland et al., Appendix D.1, from Huang's sensitivity theorem). So the claim is equivalent to $L(8,k)\le104$ for $2\le k\le23$. The proof has two parts: a reduction on paper to finitely many cases, and an exhaustive computation over those cases.

**Second check.** A second program redoes the completion search (whether a heavy half completes to a 105-edge snakepit) for every $k$, and the listing of the heavy halves for $k\le5$; the listing for $k\ge6$ is not redone. Done, with the same result: listing and completion for $k=2$, completion for $6\le k\le23$; three instances on which the second completion program reached its node limit were decided UNSAT by a third program, the SAT encoding of `src/cell_bound.py`. Still running: $3\le k\le5$ (26.0 million classes).

## The reduction (`reduction.pdf`)

Suppose $L(8,k)\ge105$ for some $k$.
- **Lemma 2.** There is then a snakepit $F$ with $k$ components and exactly 105 edges.
- **Split.** Split $F$ along a least-used coordinate. That coordinate carries $c\le\lfloor105/8\rfloor=13$ edges, and the two halves $A$ and $B$ are snakepits in $Q_7$.
- **Proposition 3, the heavy half.** Let $A$ be the half with more vertices. Then
  $$v(A)\ge\lceil(105+k)/2\rceil,\qquad k(A)\le k+\lfloor c/2\rfloor\le k+6,$$
  and $v(A)\le L(7,k(A))+k(A)$.
  - This is Östergård and Pettersson's Theorem 2 (Graphs Combin. 31 (2015), p. 1025), specialised to 105 edges in $Q_8$; they quote it there as Theorem 3 of their coil-in-the-box paper. Orland et al. also split $Q_7$ along a least-used coordinate (Appendix D.2), but keep the layer with more edges; Proposition 3 keeps the half with more vertices.
  - We add two things. Lemma 1(c) counts exactly how much of $F$'s deficit each half carries (a path end has deficit 1, an isolated vertex 2). The tie rule: when $v(A)=v(B)$, $A$ is taken to be the half with fewer components, and then $k(A)\le\lfloor(k+13)/2\rfloor$.
  - The values $L(7,k)$ for $k=1,\dots,8$, and $L(7,k)\le52$ for $k\le16$, are taken from Orland et al., Appendix D. They force $k(A)\ge4$.
- **Lemma 8 and Corollary 9, the computational criterion.** It is enough to test one representative $A$ per $\mathrm{Aut}(Q_7)$-class. The test asks whether $A$ completes, by some $B\subseteq Q_7$, to a snakepit of $Q_8$ with $k$ components, exactly 105 edges and at most 13 cross edges. If no class in the window completes, then $L(8,k)\le104$.
- **Proposition 6 and Corollary 7, the heavy layer.** These give a second way to list the heavy halves for $k\le5$. Splitting $A$ once more, along its own least-used coordinate, gives a heavy layer $L$ in $Q_6$ with $v(L)\ge27$ and $k(L)\le14$. There are 240,515 such classes, and every heavy half for $k\le5$ is built on one of them.

`windows_table.md` lists each $k$'s window: the bounds on $v(A)$ and $k(A)$, and the tie rule.

## The computation

There are two programs for each of the two steps, and a third for the few instances the second completion program cannot finish.

| step | program | method |
|---|---|---|
| list the heavy-half classes in a window | `gen/gen.c` | canonical augmentation in $Q_7$, built from $Q_6$; written from `gen/SPEC.md` alone |
| | `seeds/q7seeds2.c` | heavy halves built on the heavy $Q_6$ layers (Prop. 6, Cor. 7) |
| decide whether one half completes | `solve/solve.c` | branch and bound with propagation rules R0–R10; written from `solve/SPEC.md` alone |
| | `seeds/complete_dfs5.c` | depth-first search with decomposition |

`gen` and `solve` were written from their specifications only, without access to the other programs or to the proof's working.
- **gen:** its class lists are checked against orbit–stabiliser counts of labelled snakepits:
  - every $(v,k)$ in $Q_3$–$Q_5$;
  - $Q_6$ with $v\ge27$;
  - $Q_7$ with $v\ge59$ and $4\le k\le11$.
  - Its $Q_7$ lists give $L(7,k)$ for $1\le k\le16$, as the largest $v-k$ present: $50,50,50,52,51,50,49,48$ for $k\le8$ and $48$ for $9\le k\le16$, the values of Orland et al., Appendix D. With the forest bound $L(7,k)\le64-k$ for $k\ge17$ this reproduces $\Lambda(7)=52$ (`gen/out/validation/q7_lk.txt`).

  Details are in `gen/METHOD.md` and `gen/out/validation/`.
- **solve:** its answers to the test sets in `solve/tests/` are in `solve/out/`.
  - `records.txt`: the 111 halves of the table's record snakepits for $k=8,\dots,23$ (every least-used coordinate, every heavier half; built by `solve/testgen/records.py`). All are SAT, and `solve/check.c` accepts every witness.
  - `masked_sat.txt` and `controls.txt`: 1,965 masked instances with known completions and 5 more controls, all SAT with checked witnesses.
  - `solve/testgen/`: 3,000 small or near-solution instances, where `solve` agrees with brute force.

**First pass** (`first_pass.md`):
- k = 2: `q7seeds2` + `complete_dfs5`.
- k = 3..23: `gen` + `solve`.
- Every instance is UNSAT. A SAT answer, a time-out or a count mismatch would have stopped that $k$'s jobs; none occurred.

**Second check** (`second_check.md`): the completion of every half, and the listing for $k\le5$, are redone with the other program.
- k = 2: `solve` on the same halves, and `gen`'s classes are compared with `q7seeds2`'s, class by class.
- k = 3..5: `q7seeds2` relists the halves, and the classes are compared with `gen`'s. `complete_dfs5` decides every instance.
- k = 6..23: `complete_dfs5` decides every instance of `gen`'s lists. The few instances where it reaches its node limit are decided by a third program, the SAT encoding of `src/cell_bound.py`.

## Reproduce one window (about a minute on a laptop)

The window for $k=20$ is $v(A)\ge63$ and $4\le k(A)\le26$; $105+20$ is odd, so there is no tie case.

```
cc -O3 -o gen gen/gen.c
cc -O2 -o solve solve/solve.c
cc -O2 -o complete_dfs5 seeds/complete_dfs5.c
./gen enum7 63 4 26 -W parents.txt                      # Q6 parents of the window
./gen enum7 63 4 26 -L parents.txt > classes.txt       # 16 classes, lines "hex v k"
awk '{print $1, 20, 105, 13}' classes.txt | ./solve    # 16 lines "UNSAT time"
awk '{print $1, 0, 0, 0}' classes.txt > d.txt && NDEC=8 ./complete_dfs5 d.txt 20 105 13
                                                        # "seeds 16 SAT 0 LIMIT 0 ..."
```

Any other $k$ works the same way with its window from `windows_table.md`. For $k\ge15$ each window takes a few minutes at most on one core; $k\le14$ needs a cluster (`first_pass.md` has the CPU per $k$).

## Full run

`scripts/` holds the Slurm array scripts used on LSE's Fab cluster. They expect all binaries, `layers.txt` (the 240,515 $Q_6$ classes, written by `scripts/prep.sh`) and the scripts in one directory.
- **First pass, k ≥ 3:** `fp_gen.sh` lists the classes, `fp_split.sh` cuts each window into chunks and checks the count against `gen`'s own counts, `fp_solve.sh` decides each chunk, and `fp_check.sh` gives the verdict.
- **First pass, k = 2:** `task.sh` lists the seeds from the layers and completes them; `check.sh` gives the verdict.
- **Second check:** the `sc_*.sh` scripts (`sc_plan.sh` writes the job lists), and `cmp_task.sh` / `cmp_check.sh` for the k = 2 class comparison.
- `make_solve_count.sh` builds `solve` with a 64-bit counter in its rule R7. `sc_r7.sh` uses that build to count R7 calls on each $k$'s heaviest chunk, which shows that the 32-bit counter of the first-pass build never overflowed (`first_pass.md`).

## References

- P. Orland et al., New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction, arXiv:2607.15270 (2026), Appendix D.
- P. R. J. Östergård and V. H. Pettersson, Exhaustive search for snake-in-the-box codes, Graphs Combin. 31 (2015) 1019–1028.
- P. R. J. Östergård and V. H. Pettersson, On the maximum length of coil-in-the-box codes in dimension 8, Discrete Appl. Math. 179 (2014) 193–200.

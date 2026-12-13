# Method of `solve.c`

`solve.c` decides the completion problem of `SPEC.md` by a depth-first branch and bound over the
vertices of the upper half. Every rule below only removes partial assignments that have no
solution, so `UNSAT` means that no completion exists. A node or time limit (`-n`, `-t`) stops the
search and prints `LIMIT`, never `UNSAT`.

## Notation

- Vertices of the upper half are written $b'=b+128$ for $b\in Q_7$. $F=A\cup B'$.
- $N_7(v)$ is the neighbourhood of $v$ in $Q_7$; $\deg_F$ is the degree in $Q_8[F]$.
- The **deficiency** of $v\in F$ is $\operatorname{def}(v)=2-\deg_F(v)$; it is $\ge0$ whenever
  $\deg_F(v)\le2$.
- $N=E_0+K-|A|$, $X=|A\cap B|$ (cross edges), $c_A$ = number of components of $A$.
- A search state is a pair $(I,U)$ of disjoint subsets of $Q_7$: $I$ is the part of $B$ fixed
  so far, $U$ the undecided vertices that may still join $B$; every other vertex is excluded. A
  **completion** of $(I,U)$ is a solution $B$ with $I\subseteq B\subseteq I\cup U$. "Current $F$"
  means $A\cup I'$. A rule is **sound** if it removes no completion.

## Search

At each node the rules below are applied until nothing changes. If $U=\emptyset$, the node is a
solution exactly when $|I|=N$, $e(F)=E_0$ and $X\le C_{\max}$ (the linear-forest property is kept
by R1 and R2 at every step). Otherwise a vertex $u\in U$ is chosen and the search branches on
$u\in B$ and $u\notin B$. These two branches cover every completion, so the search is complete.

The choice of $u$ (it affects speed only): take an **open end**, a vertex $w\in I$ with
$\deg_F(w)<2$ and a neighbour in $U$, with the fewest neighbours in $U$; take $u$ among those
neighbours, preferring $u\in A$. If there is no open end, take $u\in U\cap A$ if possible, else
the smallest vertex of $U$.

## Rules

### R0. Reformulation and allowed vertices

*Rule.* Search for $B\subseteq M$ with $|B|=N$ such that $F$ induces a linear forest,
$e(F)=E_0$ and $X\le C_{\max}$. Vertices $b\notin M$ and $b\in A$ with $\deg_A(b)=2$ start
excluded.

*Proof.* If $F$ is a linear forest with $K$ components and $E_0$ edges, it is a forest, so
$|F|=E_0+K$ and $|B|=N$. Conversely if $F$ is a forest with $|F|=E_0+K$ and $e(F)=E_0$ it has
$|F|-e(F)=K$ components. A vertex $b\in A\cap B$ gets the cross edge $b\,b'$, so
$\deg_F(b)=\deg_A(b)+1\le2$ forces $\deg_A(b)\le1$.

The program also checks that $A$ induces a linear forest in $Q_7$ (degrees at most 2 and
$e(A)=|A|-c_A$). If it does not, no $F\supseteq A$ can be a linear forest; the program prints
`UNSAT` and a warning on standard error.

### R1. Degree

*Rule.* When $u$ is added, $\deg_F(u')\le2$ and every neighbour of $u'$ in the current $F$ must
have had degree at most 1, otherwise the branch fails. A vertex $w\in I$ with $\deg_F(w)=2$
(saturated) excludes all its neighbours in $U$. A vertex $u\in U$ with
$|N_7(u)\cap I|+[u\in A]\ge3$ is excluded.

*Proof.* $Q_8[F]$ must have maximum degree 2, and edges between vertices of $F$ are all present
(induced subgraph). Degrees only grow as vertices are added.

### R2. Cycles

*Rule.* For each path of the current $F$ the program stores its two ends as partners (an
isolated vertex is its own partner); adding $u$ updates them. Adding $u'$ fails if it joins two
ends that are partners. Hence, for an end $x'$ with partner $p$: if $p=y'$ is in the upper half,
$N_7(x)\cap N_7(y)\cap U$ is excluded; if $p$ is a lower vertex $a$ with $a\in U\cap N_7(x)$,
$a$ is excluded.

*Proof.* The current $F$ is a linear forest (R1, R2 by induction), so each component is a path
whose ends are exactly its vertices of degree at most 1. A new vertex $u'$ is adjacent to $u$
(if $u\in A$) and to its neighbours in $I'$. All of them have degree at most 1 (R1), so they are
ends. $u'$ closes a cycle exactly when two of them lie in one component, that is, when they are
partners. Merging two paths through $u'$ makes the outer ends partners; extending a path through
$u'$ makes $u'$ the new partner of the far end; an isolated $u'$ is its own partner. This keeps
the partner map correct.

### R3. Counts

*Rule.* Fail if $|I|>N$, $|I|+|U|<N$, $X>C_{\max}$ or $e(F)>E_0$ in the current $F$. If
$|I|=N$, exclude all of $U$. If $X=C_{\max}$, exclude $U\cap A$. If $e(F)=E_0$, exclude every
$u\in U$ that has a neighbour in $I$ or lies in $A$.

*Proof.* $|B|=N$ (R0); $X$ and $e(F)$ never decrease when vertices are added; a vertex with a
neighbour in $F$ adds an edge.

### R4. Deficiency lower bound

*Rule.* Let
$$L=\sum_{w\in I}\max\bigl(0,\;2-\deg_F(w')-|N_7(w)\cap U|\bigr)\;+\;2c_A-X-\min\bigl(|U\cap A|,\;C_{\max}-X\bigr).$$
Fail if $L>2K$.

*Proof.* For a solution, $\sum_{v\in F}\operatorname{def}(v)=2|F|-2e(F)=2(E_0+K)-2E_0=2K$.
All terms are $\ge0$. A vertex $w'$ with $w\in I$ can gain at most one neighbour from each
vertex of $U$, so its final deficiency is at least the first summand. For the lower half,
$\sum_{a\in A}(2-\deg_A(a))=2|A|-2e(A)=2c_A$, and the cross edges lower this sum by exactly the
final number of cross edges, which is at most $X+\min(|U\cap A|,C_{\max}-X)$. Vertices still to be
added have deficiency $\ge0$. So $2K\ge L$ for every completion.

### R5. Deficiency forcing

*Rule.* If $L=2K$: every $w\in I$ with $\deg_F(w')+|N_7(w)\cap U|\le2$ forces all its
neighbours in $U$ into $B$; if moreover $|U\cap A|\le C_{\max}-X$, all of $U\cap A$ is forced
into $B$. A forced vertex that cannot be added (R1, R2, R3) fails the node.

*Proof.* In the proof of R4 each term is a lower bound on a separate part of the final
deficiency, and the total is exactly $2K=L$, so every term must be attained. For such a $w$,
leaving out one neighbour from $U$ raises its final deficiency above its term. If
$|U\cap A|\le C_{\max}-X$, the lower-half term is attained only when all of $U\cap A$ joins $B$.

### R6. Deficiency of a new vertex

*Rule.* For $u\in U$ let $\mathrm{pd}(u)=|N_7(u)\cap(I\cup U)|+[u\in A]$. Exclude $u$ if
$2-\mathrm{pd}(u)>2K-L$.

*Proof.* If $u\in B$ then $\deg_F(u')\le\mathrm{pd}(u)$, so $\operatorname{def}(u')\ge2-\mathrm{pd}(u)$.
$u'$ is not among the vertices counted in $L$, so the final total is at least
$L+2-\mathrm{pd}(u)>2K$.

### R7. Systems of components

*Rule.* Every component $C$ of the current $F$ has two end slots (one at each end of a path, two
at an isolated vertex). A slot at an upper end $x'$ is *open* if $x$ has a neighbour in $U$ (an
upper end has $\min(2-\deg_F(x'),|N_7(x)\cap U|)$ open slots); a slot at a lower end $a$ is open
if $a\in U$; $d(C)$ is the number of slots of $C$ that are not open. A *region* is a connected
component of $Q_7[U]$. An open slot at $x'$ touches the regions that contain a neighbour of $x$
in $U$; an open slot at $a$ touches the region of $a$. Group the components into *systems*: two
components are in one system if they are linked by a chain of regions touched by their open
slots. Let
$$L_7=\sum_{\text{systems }\Sigma}\max\Bigl(2,\;\sum_{C\in\Sigma}d(C)\Bigr).$$
Fail if $L_7>2K$. If $2K-L_7<2$, exclude every region touched by no open slot.

*Proof.* Take a completion and a final component $P$ (a path of the final $F$). If $P$ contains
current components $C_1$ and $C_2$, walk along $P$ from one to the other. Between consecutive
current components the walk passes only through new vertices (two vertices of the current $F$
that are adjacent already lie in one current component), and these new vertices are in $U$ and
consecutive, so they lie in one region $Z$. The first new vertex is a neighbour of an end of the
previous current component through an edge that raises that end's degree, so that end had an
open slot touching $Z$; the same holds at the next current component. Hence all current
components inside $P$ belong to one system, and different systems end in disjoint sets of final
components. Each final component has total deficiency exactly 2. A slot that is not open stays a
unit of deficiency of its end vertex. So the final components meeting system $\Sigma$ carry
deficiency at least $\max(2,\sum_{C\in\Sigma}d(C))$, and summing over systems gives
$2K\ge L_7$. A region touched by no open slot can only receive vertices of final components made
entirely of new vertices (the walk argument again); such a component adds a further deficiency
of 2, impossible when $2K-L_7<2$.

### R8. Q4 table bound

*Rule.* $F_4(m)$ is the largest $|S|$ with $S\subseteq m\subseteq Q_4$ and $Q_4[S]$ a linear
forest (a 65,536-entry table, built by checking every subset of $Q_4$). For each of the 35 ways
to split $Q_7$ into eight $Q_4$ subcubes (one per 4-set of coordinates), sum $F_4$ over the
subcubes of $x=I\cup U$; fail if the smallest sum is below $N$. The sum is recomputed only when
the last computed value minus the number of vertices removed from $x$ since then is below $N$.

*Proof.* For a completion $B$ and a subcube $Q$, $B\cap Q\subseteq x\cap Q$ and $Q_4[B\cap Q]$ is
an induced subgraph of the linear forest $Q_8[F]$, hence a linear forest; so
$|B|=\sum_Q|B\cap Q|\le\sum_Q F_4(x\cap Q)$. Laziness: removing one vertex from $m$ lowers
$F_4(m)$ by at most 1 (drop that vertex from an optimal $S$), so each sum, and their minimum,
falls by at most the number of removed vertices; $x$ only shrinks along a branch.

### R9. Parity

*Rule.* With $\delta=|B\cap\mathrm{Even}_7|-|B\cap\mathrm{Odd}_7|$ (Hamming-weight parity in
$Q_7$), $\delta\in[d_{lo},d_{hi}]=[a_e-a_o-K,\;a_e-a_o+K]$ where $a_e,a_o$ count the even and
odd vertices of $A$. Fail if $2|x\cap\mathrm{Odd}_7|+d_{hi}<N$ or
$2|x\cap\mathrm{Even}_7|-d_{lo}<N$.

*Proof.* $Q_8$ is bipartite and every component of $F$ is a path, whose vertices alternate in
parity, so $F_{\mathrm{even}}-F_{\mathrm{odd}}\in[-K,K]$. The vertex $b'=b+128$ has weight
$\mathrm{wt}(b)+1$, so $F_{\mathrm{even}}-F_{\mathrm{odd}}=(a_e-a_o)-\delta$. Then
$N=2|B\cap\mathrm{Odd}_7|+\delta\le2|x\cap\mathrm{Odd}_7|+d_{hi}$, and symmetrically.

### R10. Q4 bound with degree needs

*Rule.* Fix the partition $P$ that gave the smallest sum in the last evaluation of R8. For a
subcube $Q$ of $P$ and $v\in U\cap Q$, let $\mathrm{ext}(v)$ be the number of neighbours of $v$
in $Q_7$ outside $Q$ that lie in $I\cup U$, plus $[v\in A]$, and
$\mathrm{need}(v)=\max(0,2-\mathrm{ext}(v))$. For $S\subseteq Q$ let
$\mathrm{viol}(S)=\sum_{v\in S\cap U}\max(0,\mathrm{need}(v)-\deg_{Q_4[S]}(v))$, and
$\mathrm{best}_Q(j)=\max\{|S|: I\cap Q\subseteq S\subseteq(I\cup U)\cap Q,\ Q_4[S]\text{ a linear forest},\ \mathrm{viol}(S)\le j\}$
(computed exactly by a small search over $S$ and cached). With $\sigma=2K-L$ (from R4), fail if
$$\max\Bigl\{\sum_Q\mathrm{best}_Q(j_Q):\ \sum_Q j_Q\le\sigma\Bigr\}<N$$
(a knapsack over the eight subcubes; the rule is used when $\sigma\le15$).

*Proof.* Let $B$ be a completion and $v\in B\cap U$, $v\in Q$. The neighbours of $v'$ in $F$ are
its neighbours in $B'\cap Q'$, its neighbours in $B'$ outside $Q'$ (at most the number of
$I\cup U$ neighbours outside $Q$) and $v$ itself if $v\in A$. So
$\deg_F(v')\le\deg_{Q_4[B\cap Q]}(v)+\mathrm{ext}(v)$ and
$\operatorname{def}(v')\ge\max(0,\mathrm{need}(v)-\deg_{Q_4[B\cap Q]}(v))$. Summing over the new
vertices, $\sum_Q\mathrm{viol}(B\cap Q)\le$ (deficiency of the new vertices) $\le2K-L=\sigma$,
since R4 bounds the deficiency of the current vertices by $L$. Each $B\cap Q$ is one of the sets
in the definition of $\mathrm{best}_Q(\mathrm{viol}(B\cap Q))$ (it contains $I\cap Q$ and is a
linear forest as in R8). So $N=|B|\le\sum_Q\mathrm{best}_Q(j_Q)$ with
$j_Q=\mathrm{viol}(B\cap Q)$ and $\sum j_Q\le\sigma$.

The search that computes $\mathrm{best}_Q$ visits subsets $S$ in a fixed vertex order and prunes
a branch when (a) the violation counted with degrees inside $S\cup\{\text{remaining vertices}\}$
already exceeds the cap (degrees can only fall, so the final violation is at least this), or (b)
$F_4(S\cup\text{remaining})$ is at most the best size already found for that violation level
(every completion of the branch has size at most $F_4$ and violation at least that level, and
$\mathrm{best}$ is non-decreasing in $j$). Neither prune loses a maximum. When no admissible $S$
exists, 0 is stored; that overestimates $-\infty$, so the bound stays valid.

## Limits

`-n NODES` and `-t SECONDS` stop the search of one instance; the line is then `LIMIT`. A limit
never produces `UNSAT`.

## Checker

`check.c` reads the instance file and the output file, rebuilds $F$ from $A$ and the listed $B$
with plain arrays, and checks: elements in $0..127$, distinct and in $M$; every vertex of
$Q_8[F]$ has degree at most 2; the number of components (breadth-first search) is $K$; the
number of edges is $E_0$ and equals $|F|-K$ (no cycle); the number of cross edges is at most
$C_{\max}$. It uses no code from `solve.c`.

## Files and usage

- `solve.c`: build with `cc -O3 -o solve solve.c`. Run `solve [-n NODES] [-t SECONDS] [-v] FILE`;
  `-v` prints node counts per instance on standard error. Building with any of `-DNO_R5`,
  `-DNO_R6`, `-DNO_R7`, `-DNO_R9`, `-DNO_R10` switches that rule off; every such build is still
  exact, only slower.
- `check.c`: `cc -O2 -o check check.c`, then `check INSTANCES OUTPUTS`.
- `summarize.py OUT...`: counts of SAT / UNSAT / LIMIT and mean and maximum time per instance.
- `testgen/`: `gen_small.py` (random instances with masks of at most 22 vertices),
  `gen_near.py` (masks of $N$ to $N+3$ vertices around known solutions) and `brute.c`
  (tries every $N$-subset of $M$), for comparing `solve` with exhaustive search.
- `out/<test>.txt`: the solver's answers to `tests/<test>.txt`, one line per instance in input
  order.

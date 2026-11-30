# Problem statement: Snakepit-in-the-Box, dimensions 8 and 9

Source: P. Orland, L. Fagan, M. Tarquini, D. Passaro, M. Manko, E. Heyes, A. Gruen, G. Butbaia, J. Tan, S. Gukov,
*New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction*, arXiv:2607.15270**v3** (30 Sep 2026),
cited below as [OFT+]. Section numbers follow the v3 PDF: Section 3 "Snakes and Snakepits" (Definitions 1–3), Section 7
"Snakepit-in-the-Box" (Proposition 1, Table 3), Appendix D "Snakepit Benchmark and Mathematical Support". Data:
https://github.com/Math-AI-Caltech/Snake-in-the-Box, commit `46c7653` (1 Oct 2026), folder `Snakepits/`, cited as
[DATA].

## 1. Definitions

**The cube.** [OFT+, §3]: "Vertices of $Q_n$ are binary strings, with coordinates indexed from $0$ to $n-1$. An edge
flips one coordinate." In the data files a vertex is an integer in $[0, 2^n)$ whose bit $j$ is coordinate $j$
([DATA] `Snakepits/README.md`). So two vertices $u \ne v$ are adjacent exactly when $u \oplus v$ (bitwise XOR) is a
power of two.

**Snake.** [OFT+, §3, Definition 1 "Snakes and coils"]: "A snake in $Q_n$ is an induced path $(v_0,\ldots,v_L)$ of
distinct vertices. Consecutive vertices are adjacent and nonconsecutive vertices are not. Its length is $L$, and it has
$L+1$ vertices. We write $a(n)$ for the maximum snake length."

**Snakepit.** [OFT+, §3, Definition 2 "Snakepit"]: "A snakepit $F$ is an induced linear forest in $Q_n$. Equivalently, it
is a collection of (possibly length 0) snakes with no cube edge between vertices in distinct components. Write $v(F)$,
$c(F)$ and $e(F)$ for its numbers of vertices, components and edges, respectively. Since each component is a path, we
have that $e(F)=v(F)-c(F)$."

Operationally: a vertex set $S \subseteq V(Q_n)$ is a snakepit when the subgraph of $Q_n$ induced on $S$ (all cube
edges with both ends in $S$) has every vertex of degree at most 2 and contains no cycle. Its components are paths,
isolated vertices counting as paths of length 0. [DATA] `Snakepits/README.md` uses the same definition: "a vertex
set whose induced subgraph is a linear forest (a disjoint union of induced paths, isolated vertices allowed)".

**$L(n,k)$.** [OFT+, §3]: "The Snakepit-in-the-Box problem asks for the maximum edge count of a snakepit in $Q_n$. Its
finer breakdown by component count is $L(n,k)=\max\{e(F):F\text{ is a snakepit in }Q_n,\ c(F)=k\}$, for feasible
$k\geq1$. In particular, $L(n,1)=a(n)$."

**$\Lambda(n)$.** [OFT+, §7]: "$\Lambda(n)=\max_{k\geq1}L(n,k)$ be the maximum edge count over all snakepits in $Q_n$."

**Product snakepit.** [OFT+, §3, Definition 3 "Product snakepit"]: "Let $A$ and $B$ be snakepits in $Q_m$ with no
common vertices and let $n>m$. In $Q_n=Q_{n-m}\times Q_m$, place a copy of $A$ over each even-parity vertex of
$Q_{n-m}$ and a copy of $B$ over each odd-parity vertex." The result is a snakepit with
$e(F)=2^{n-m-1}(e(A)+e(B))$ and $c(F)=2^{n-m-1}(c(A)+c(B))$.

**$D(a)$.** [OFT+, §7]: "Let $D(a)$ be the maximum of $e(A)+e(B)$ over vertex-disjoint snakepits $A,B$ in $Q_a$."
($A$ and $B$ need only share no vertex; cube edges between $A$ and $B$ are allowed.)

## 2. Known results used as facts

**Forest bound.** [OFT+, App. D, eq. (forest-bound)]: by Huang's sensitivity theorem, for $n\geq5$ any set of more
than $2^{n-1}$ vertices induces a vertex of degree at least $\sqrt n>2$, so every snakepit has at most half the cube's
vertices:
$$L(n,k)+k\leq 2^{n-1},$$
"which also holds at $n=4$ by enumeration". Consequence used below: a snakepit with $k$ components and exactly
$2^{n-1}$ vertices has $2^{n-1}-k$ edges and **proves $L(n,k)=2^{n-1}-k$ exactly**.

**Product bound.** [OFT+, §7]: two vertex-disjoint length-13 snakes in $Q_5$ give
$\Lambda(n)\geq 13\cdot 2^{n-5}$ for $n\ge5$; "this construction gives $104$ edges in $Q_8$ and $208$ in $Q_9$. A
pit-mode variant of our annealer never exceeded these across $24$ two-hour runs in $Q_9$ (Appendix [D]); their
optimality is open."

**Proposition 1** [OFT+, §7, `prop:density`]: "The edge density $\Lambda(n)/2^n$ converges, and its limit $\rho$
satisfies $\rho=\sup_a\frac{D(a)}{2^{a+1}}$, $\frac{13}{32}\leq\rho\leq\frac12$." The proof (App. D) shows
$D(a+b)\ge 2^b D(a)$, $\Lambda(n)\ge D(n-1)$, and $D(n)\le 2\Lambda(n)\le 2^n$.

**Central question** [OFT+, §7]: "Improving on the $Q_5$ pair, or proving that no pair in any dimension does, is the
benchmark's central asymptotic question." [OFT+, App. D, end of proof of Prop. 1]: the $Q_5$ pair's "products attain
$D(6)=52$ and $D(7)=104$, which are exact by $D(n)\leq2\Lambda(n)$; the first open base that could improve $13/32$ is
$Q_8$, where a pair needs at least $209$ edges."

**Exact small values** [OFT+, App. D]: $(\Lambda(n))_{n=1}^{7}=(1,2,4,7,13,26,52)$; the $Q_7$ value is proved by a
computer-assisted split-and-CP-SAT argument (App. D, "Exactness in dimension 7"). $L(8,1)=a(8)=98$ (the paper's Related Work
credits the snake optima through $Q_8$ to Kochut 1996 and Östergård and Pettersson 2015).

**Search budget already spent by the authors** [OFT+, App. D "Benchmark calibration"]: "Neither $32$ runs in $Q_8$
nor $24$ two-hour runs in $Q_9$ exceeded the product values $104$ and $208$."

## 3. Current records for n = 8 and n = 9

From [DATA] `Snakepits/master_table.csv` (columns `n,k,lower,source`), which "agree[s] with the paper's
Snakepit-in-the-Box table". Rows compressed into runs; every cell is a lower bound unless marked exact. The paper's Table 3 shows only
$k\le8$ and marks $L(8,1)=98$ exact; the other exact marks below are this file's deduction from the forest bound
(a cell with $L+k=2^{n-1}$ meets it), not the paper's.

**n = 8** (k = 1…128; forest bound $L(8,k)\le 128-k$):
1–2: 98 (k = 1 exact); 3–5: 100; 6: 101; 7: 102; 8–16: 104→96 (−1 per k); 17–32: 96 (k = 32 exact); 33–40: 94→80
(−2 per k); 41–48: 80 (k = 48 exact); 49–56: 78→64 (−2 per k); 57–64: 64 (k = 64 exact); 65–81: 62→30 (−2 per k);
82: 30; 83–84: 28; 85–86: 26; 87–88: 24; 89–90: 22; 91–96: 20; 97–99: 18→14 (−2 per k); 100: 14; 101–106: 12;
107: 10; 108–109: 8; 110–112: 6; 113–116: 4; 117–121: 2; 122–128: 0 (k = 128 exact).

**n = 9** (k = 1…256; forest bound $L(9,k)\le 256-k$):
1: 191; 2: 190; 3: 191; 4: 196; 5: 197; 6–11: 200; 12–13: 202; 14: 204; 15: 206; 16–32: 208→192 (−1 per k); 33–64:
192 (k = 64 exact); 65–80: 190→160 (−2 per k); 81–96: 160 (k = 96 exact); 97–112: 158→128 (−2 per k); 113–128: 128
(k = 128 exact); 129–161: 126→62 (−2 per k); 162: 62; then pairs of equal values 163–164: 60, …, 191–192: 32; then triples 193–195: 30, …,
214–216: 16; 217–227: 14; 228: 12; 229–230: 10; 231–233: 8; 234–237: 6; 238–242: 4; 243–248: 2; 249–256: 0
(k = 256 exact).

**Provenance.** The `source` column says how each witness was made. Of the 128 cells for n = 8, 97 come from
elementary moves on a neighbouring cell's witness (`cut of` 44, `delete isolated of` 45, `free vertex of` 8); for
n = 9, 213 of 256 do (`cut of` 92, `delete isolated of` 85, `free vertex of` 36). [DATA] `Snakepits/README.md` lists
these as "elementary moves applied to earlier witnesses". The rest: the pit annealer (`annealer:*`; n = 8, k = 1–16
and n = 9, k = 2–32), a CP-SAT model (`L8_k*.txt`; n = 8, eleven cells with k ≥ 96), the record snake
(`snake191`, n = 9, k = 1), and explicit constructions (`lift of Q_4 base (P4,P4)`, `(P5,P2,K1)` and `(4 edges)` at
n = 8, k = 32, 48, 64 and n = 9, k = 64, 96, 128; `star m=1…7` at n = 9, k = 227, 228, 230, 233, 237, 242, 248; `all even vertices` at
k = 2^{n−1}). The annealer cells n = 8, k = 9–16 and n = 9, k = 17–32 also drop by exactly one edge per extra
component.

## 4. The questions of this probe

**Q2 (cells).** Find snakepits in $Q_8$ or $Q_9$ with exactly $k$ components and more edges than the current lower
bound for that $(n,k)$ in section 3 above. Any such snakepit is a new record for that cell. If it has exactly $2^{n-1}$ vertices
it also proves the cell's exact value.

**Q1 (density).** Either (a) find vertex-disjoint snakepits $A,B$ in $Q_8$ with $e(A)+e(B)\ge 209$, which would give
$\rho\ge 209/512>13/32$ and, since $D(8)\le 2\Lambda(8)$, would require $\Lambda(8)\ge105$; or (b) prove
$\Lambda(8)=104$, which shows $D(8)\le 208$, so base $Q_8$ cannot improve $13/32$. (Likewise in $Q_9$ a pair needs
$e(A)+e(B)\ge 417$, which requires $\Lambda(9)\ge 209$.) A single snakepit in $Q_8$ with 105 edges would itself be new
(it would show the product construction is not optimal in $Q_8$) without by itself improving $\rho$.

## 5. Witness formats

**Single snakepit** ([DATA] `Snakepits/README.md`, "Formats"): one JSON object per line,

```json
{"n": 7, "k": 4, "L": 52, "vertices": [0, 1, 2, ...], "source": "class52/classes.txt"}
```

"`vertices` are integers in $[0,2^n)$; bit $j$ of a vertex is coordinate $j$. The claim is that $Q_n$ induced on these
vertices is a linear forest with exactly `k` components and `L` edges, which certifies $L(n,k)\geq L$."

**Disjoint pair** (this probe's own format; the benchmark has none): one JSON object per line,

```json
{"n": 8, "pair": true, "A": [...], "B": [...], "eA": 104, "eB": 105, "source": "..."}
```

The claim is that `A` and `B` are each snakepits in $Q_n$ (as above), share no vertex, and have `eA` and `eB` edges,
which certifies $D(n)\ge$ `eA + eB`.

**Submission rule** ([DATA] `Snakepits/README.md`, "Submitting a new entry"): "Improvements should come with an
explicit snakepit (a vertex list in the format above) and a description of the search and its budget." [OFT+, §7]:
"Entries should come with an explicit snakepit and the search budget".

## 6. What a checker must do

For every witness line: the vertices are distinct integers in $[0,2^n)$; the induced subgraph has maximum degree
$\le 2$ and no cycle; its number of components equals the claimed $k$ and its number of edges the claimed $L$ (so
$L = |\text{vertices}| - k$); compare $L$ with `master_table.csv` for that $(n,k)$ and report "improves", "equals" or
"below"; report "exact by the forest bound" when $L + k = 2^{n-1}$ (valid for $n \ge 4$). For a pair line: both
parts pass the single-pit check, they are disjoint, and $e(A)+e(B)$ is reported against $208$ (for $n = 8$) or
$2^{n-5}\cdot 26$ in general (the product value $D(n)\ge 26\cdot 2^{n-5}$). All arithmetic is on integers.

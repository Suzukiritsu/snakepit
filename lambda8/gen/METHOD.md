# Method of `gen`

`gen` lists the Aut(Q_n)-classes of snakepits (sets S of vertices of Q_n inducing a linear
forest) with v(S) >= VMIN and KMIN <= k(S) <= KMAX, one canonical form per class, for n <= 7.
It builds the classes of Q_n from the classes of Q_{n-1} (one half of the cube) by an
exhaustive search for the other half, with a canonical-parent rule that makes every class
come out exactly once. Q_{n-1} is handled the same way, down to an exhaustive base case.

Notation. Vertices of Q_n are 0..2^n-1; e_d = 2^d. For a direction d and a side s in {0,1}
the half H(d,s) = {x : bit d of x is s}, indexed 2d+s; each half induces a copy of Q_{n-1}.
num(T) = sum_{x in T} 2^x (the number the encoding writes in hex). The root half is
H* = H(n-1,0), the lower half; a set S of Q_n is written S = A ∪ (B + 2^{n-1}) with A, B
subsets of Q_{n-1} (A = S ∩ H*, B = the upper half moved down). e(T) is the number of edges
induced by T.

## 1. Facts about Q_n that are used

**F1 (automorphisms).** Aut(Q_n) = {x -> π(x) XOR c}, π a permutation of the bit positions,
c in Q_n, and these 2^n n! maps are distinct. *Proof.* Each such map preserves Hamming
distance, so it is an automorphism, and distinct (π,c) give distinct maps (c = image of 0,
π read off from the images of the e_d). Conversely let g be an automorphism; composing with
a translation we may assume g(0) = 0. Then g preserves the distance to 0 (the weight) and
permutes the neighbours e_0..e_{n-1} of 0, say g(e_i) = e_{π(i)}. By induction on the weight
w >= 2: x of weight w is the only vertex of weight w adjacent to both x^e_i and x^e_j for
two distinct bits i, j of x; g(x) has weight w and is adjacent to g(x^e_i) = π(x^e_i) and
g(x^e_j) = π(x^e_j), which forces g(x) = π(x). So g = π. ∎
Checked by computation as well: `canontest` builds the 2^n n! maps for n = 4..7 and uses them
for the brute-force canonical form; on Q4 the 65,536 subsets fall into 402 orbits, the known
number of classes of Boolean functions of 4 variables under permutation and complementation
of the inputs (OEIS A000616).

The canonical-form search uses the parametrisation f^{-1}(z) = u XOR (sum_{i: z_i = 1} e_{d_i}),
with u a vertex and (d_0..d_{n-1}) an ordering of the directions. This is a bijection with
Aut(Q_n): u = f^{-1}(0), and d_i is fixed by f^{-1}(e_i) = u XOR e_{d_i}.

**F2 (heredity).** Deleting vertices from a disjoint union of paths leaves a disjoint union of
paths. So every subset of a snakepit is a snakepit; in particular S ∩ H is a snakepit of the
half H, and a set that fails to be a snakepit stays so when vertices are added.

**F3 (counting).** In a linear forest with v vertices, e edges and k components, e = v - k
(a forest) and sum_x (2 - deg x) = 2v - 2e = 2k.

**F4 (block table).** T_b[U] = the largest |L| with L ⊆ U and L a linear forest of Q_b,
for every subset U of Q_b, b <= 4. Computed exhaustively: every one of the 2^(2^b) subsets is
tested, then T_b[U] = max over subsets (a subset-maximum sweep over the 2^b bits). Nothing
else about largest snakepits in subcubes is assumed anywhere.

## 2. Canonical form (`canon`)

The spec's canonical form is the image g(S) with the smallest num. Write t(x) = x XOR (2^n-1)
(an automorphism) and g = t∘f. Then num(g(S)) = sum over z with f^{-1}(z) in S of
2^{2^n-1-z}, so num(g(S)) is smallest exactly when the 0/1 sequence
s^f = ([f^{-1}(0) in S], [f^{-1}(1) in S], [f^{-1}(2) in S], ...) is lexicographically
smallest, z = 0 first.

With the parametrisation of F1, the entries z < 2^j of s^f depend only on (u, d_0..d_{j-1}).
The search goes level by level: level 0 keeps the vertices u with the smallest bit [u in S];
level j+1 extends every kept (u, d_0..d_{j-1}) by every unused direction d_j, computes the
block z = 2^j..2^{j+1}-1, and keeps the extensions whose block is lexicographically smallest
(all ties kept). *Correctness.* By induction on j, the kept partial maps are exactly the
prefixes (u, d_0..d_{j-1}) of the maps f whose first 2^j entries equal the minimum over all f
of the first 2^j entries: an f is lexicographically minimal on 2^{j+1} entries iff its first
2^j entries are minimal and, among maps with that minimal prefix, its next block is minimal.
After level n the kept maps are all f minimising s^f, and C = t(f(S)) for any of them.
The kept list F = {g = t∘f : g(S) = C} is a coset g_0 Aut(S), so |F| = |Aut(S)|; it is used
for the stabiliser of a parent and for the tie-break of section 3. Survivor lists have room
for all 2^n n! maps, so any input works (the empty set keeps all 645,120 at n = 7).

## 3. Classes of Q_n from classes of Q_{n-1}: canonical parent

Stab(H*) in Aut(Q_n) is G0 = {π(x) XOR c : π(n-1) = n-1, c_{n-1} = 0}. It acts on both halves
by one and the same element of Aut(Q_{n-1}), so it acts on pairs (A,B) diagonally, and it is
isomorphic to Aut(Q_{n-1}).

**Key of a half.** κ(S,H) = (|S ∩ H|, e(S ∩ H)), compared lexicographically. κ(gS, gH) =
κ(S,H) for every automorphism g.

**Canonical half.** For a set C equal to its canonical form, m0(C) = the half of smallest
index among the halves of largest κ(C,·). For any S with C = canon(S) and F as in section 2,
m(S) = {g^{-1}(m0(C)) : g in F}.
- m(S) is one Aut(S)-orbit of halves (F = g_0 Aut(S)).
- m(hS) = h m(S) for every automorphism h (canon(hS) = C and F(hS) = F(S) h^{-1}).
- m(S) ⊆ argmax κ(S,·) (g preserves κ).

**Acceptance rule.** A pair (A,B) is output iff H* ∈ m(S).

**Theorem.** Let R contain exactly one pair from every G0-orbit of qualifying sets S
(qualifying = snakepit with v >= VMIN, KMIN <= k <= KMAX; all three are invariant). Then the
accepted members of R are in bijection with the Aut(Q_n)-classes of qualifying sets.
*Proof.* Onto: given S pick H in m(S) and an automorphism g with gH = H* (Aut(Q_n) is
transitive on halves by F1). Then H* ∈ g m(S) = m(gS). Let r ∈ R be the member of the
G0-orbit of gS, r = h g S with h in G0; then m(r) = h m(gS) ∋ hH* = H*, so r is accepted and
r ~ S. One-to-one: let r1, r2 ∈ R be accepted with r2 = g r1. Then g H* ∈ g m(r1) = m(r2) and
H* ∈ m(r2); m(r2) is one Aut(r2)-orbit, so a g H* = H* for some a in Aut(r2). Then
ag ∈ G0 and ag r1 = a r2 = r2, so r1 and r2 are in one G0-orbit, hence r1 = r2. ∎

**Choice of R.** A runs over the canonical forms of the classes of Q_{n-1}; for a fixed A,
B runs over the sets that come first in their Aut(A)-orbit in the total order <*, where
X <* Y iff the smallest position at which X and Y differ lies in X (Aut(A) is the survivor
list F of canon(A), which contains the identity because A is canonical; each element is
applied to B as a permutation of the positions). G0-orbits of pairs correspond one-to-one
to (class of A, Aut(A)-orbit of B), so this R has one pair per G0-orbit.

**Consequences used to restrict the search** (each follows from H* ∈ m(S) ⊆ argmax κ, so a
pair that violates one would be rejected anyway):
- |A| >= |S ∩ H| for every half H. With H = the upper half: |B| <= |A|, so |A| >= ceil(v/2)
  and the parents are the classes of Q_{n-1} with v >= ceil(VMIN/2), of any k.
- For d < n-1: |A ∩ H(d,s)| + |B ∩ H(d,s)| <= |A| = a_{d,0} + a_{d,1}, i.e. the cap
  b_{d,s} <= a_{d,1-s}, where a_{d,s} = |A ∩ H(d,s)|, b_{d,s} = |B ∩ H(d,s)|.

**Leaf test.** Keys of all 2n halves of S. If some half has a larger key than H*, reject.
If H* is the only half with the largest key, then m(S) = {H*}: accept. Otherwise compute
C = canon(S) and F, find m0(C), and accept iff g(H*) = m0(C) for some g in F (g maps H(d,s)
to H(i, 1 XOR s XOR u_d) where d_i = d). canon(S) is computed for every accepted set anyway,
since it is the output.

## 4. The search for B (one parent A)

Exhaustive depth-first search over the positions x = 0, 1, ..., 2^{n-1}-1 of the upper half,
each either put into B or left out. State: the degree of every vertex of S = A ∪ B_partial,
for every path end the other end of its path (A's paths are traced first), the counts
b_{d,s}, a mask `allowed` of undecided positions that may still be added, the running edge
count, and E (below). Each rule below removes only branches that contain no accepted pair:

1. **Insertion test (exact).** x may join if it has at most two neighbours in S (its upper
   neighbours already in B, and x itself in A), each of degree <= 1, and if two, they are not
   the two ends of one path (that closes a cycle). A failure means the partial S is not a
   snakepit; by F2 no extension is.
2. **Disallowed positions.** A position stays out of `allowed` once (a) it is in A with A-degree
   2 (the cross edge would give degree 3), (b) it is adjacent to a vertex of S of degree 2, (c)
   it has three neighbours in S, (d) its half (d,s) has reached the cap, or (e) |B| = |A|.
   Each condition persists as B grows, and each makes the insertion test (or a cap) fail.
3. **Caps.** b_{d,s} <= a_{d,1-s} and |B| <= |A|, from section 3.
4. **Size bound.** The final B lies inside av = B ∪ allowed. For every aligned Q_b block of
   the upper half (b = min(n-1, 4)), B ∩ block is a linear forest of Q_b (F2) inside av, so
   |B ∩ block| <= T_b[av ∩ block] (F4); and for every direction d,
   |B| <= sum_s min(cap(d,s), |av ∩ H(d,s)|). The branch is cut when the smaller of the two
   bounds is below need = VMIN - |A|.
5. **Component bound** (top level only, i.e. when KMAX is finite). By F3, 2k = sum over the
   final S of (2 - deg). Vertices added later contribute >= 0. A vertex w already in S can
   gain neighbours only from positions in `allowed` (rule 2): a vertex of A only through its
   own upper copy, a vertex of B only through its allowed upper neighbours. So
   2k >= sum over w in S of (2 - min(2, deg(w) + an(w))), an(w) = number of allowed
   neighbours, computed with bit-sliced counters; the branch is cut when this exceeds 2 KMAX.
6. **Orbit test.** Positions 0..x-1 are decided. For each non-identity g in Aut(A), compare
   B and g(B) position by position from 0, as long as both entries are decided (position p
   for B, position g^{-1}(p) for g(B)); at the first difference, if p lies in g(B) and not in
   B, then every completion B' has g(B') <* B' with the same first difference, so B' is not
   first in its orbit and the branch is cut. (If an undecided entry is reached first, nothing
   is concluded.)
7. **Leaf.** |B| >= need, KMIN <= k <= KMAX with k = v - e (F3), B first in its Aut(A)-orbit
   under <*, then the leaf test of section 3.

## 5. Recursion, base case, output

`enum n VMIN KMIN KMAX` takes as parents the output of `enum n-1 ceil(VMIN/2) 0 ∞` (sorted
by num), down to the base dimension b (default 4), where all 2^(2^b) subsets are tested and
the snakepits with canon(S) = S kept. The base can be lowered to 1 (`-b 1`): then Q2, Q3, Q4
are built by the same search, which tests the search on cases with exhaustive answers.
Classes go to stdout as `canonhex v k` (`-a` adds |Aut(S)|); stderr gets, per (v,k), the number
of classes and the sum of |Aut(Q_n)|/|Aut(S)| (the number of labelled sets in those classes).

## 6. Splitting into pieces

`-p I -q M` runs the parents whose index in the sorted parent list is congruent to I mod M.
The parent list is a deterministic function of (n, VMIN) (it can be written once with `-W`
and read with `-L`). By the theorem every class is produced by exactly one (parent, B), so
the M pieces output disjoint sets of classes whose union is the full answer; the per-(v,k)
counts of the pieces add up.

For a cluster: build with `cc -O3 -mpopcnt -o gen gen.c` (the code uses only `__int128`,
`__builtin_popcountll` and `__builtin_ctzll`); write the parent list once with
`gen enum7 54 4 11 -W parents54.txt` (245,853 classes of Q6 with v >= 27, 2.5 s), then job I of
M runs `gen enum7 54 4 11 -L parents54.txt -p I -q M > piece_I.out 2> piece_I.err` (without
`-L` each job recomputes the same list itself). `merge.py` sums the counts and checks that
no canonical form appears twice. Interleaving by index mod M spreads the expensive parents
(the few with |A| >= 29) over the pieces; the most expensive single parent measured for
VMIN = 54 took 67 s, so pieces stay balanced down to a few seconds each. A piece used under
9 MB of memory (measured: maximum resident set 8.7 MB for piece 782 of 2000 of
`enum7 54 4 11`, parents recomputed). An x86-64 build with `-mpopcnt` (cross-compiled,
run under Rosetta) gives the same 240,515 classes for `enum6 27 14` as the arm64 build.

## 7. Independent checks (programs that share no code with `gen.c`)

- `canontest.c`: builds all 2^n n! maps (π, c) explicitly and computes the smallest image of a
  set by trying every one, the orbit of a set, and |Aut(S)| by counting the maps that fix S.
- `labcount_simple.c`: plain include/exclude search over all vertices (no pruning when
  VMIN = 0), used to check `labcount` on Q3-Q5.
- `labcount.c` (`labcount`, and `labcount7` built with `-DWIDE` for Q7): counts labelled
  snakepits by (v,k) with its own depth-first search (union-find with rollback for cycles, its
  own exhaustive Q4 table, its own pruning). Its rooted mode `-r L` (L = 2, 3, 4) needs
  VMIN > (L-1) KMAX, so that every counted set has a component with at least L vertices.
  Let E(S) be the set of ordered L-tuples formed by the first L vertices of such a component
  read from one of its ends; |E(S)| = R(S) = 2 (number of components with >= L vertices).
  An ordered induced path on 4 vertices is (x, x^e_a, x^e_a^e_b, x^e_a^e_b^e_c) with a, b, c
  distinct (c = a would make x^e_b adjacent to x), so there are P_L = 2^n n (n-1) (n-2)
  of them for L = 4 (2^n n (n-1) for L = 3, 2^n n for L = 2), and by F1 the automorphism
  y -> π(y) XOR x with π(0,1,2) = (a,b,c) maps t0 = (0, 1, 3, 7) (cut to L entries) to any of
  them. Then #sets = sum_S sum_{t in E(S)} 1/R(S) = sum_t sum_{S: t in E(S)} 1/R(S), and the
  automorphism carrying t0 to t is a bijection between {S : t0 in E(S)} and {S : t in E(S)}
  preserving v, k and R, so #sets(v,k) = P_L * sum over {S : t0 in E(S)} of 1/R(S). Only
  those S are searched (t0 put in S, the neighbours that would change the path from 0
  excluded). `combine_rooted.py` adds rooted pieces exactly with fractions.
- Orbit-stabiliser test: for a class with representative S, |Aut(Q_n)|/|Aut(S)| labelled sets
  belong to it, so for every (v,k) the labelled count must equal the sum of |Aut(Q_n)|/|Aut(S)|
  over the classes `gen` lists with that (v,k) (printed on stderr). A missed class, a repeated
  class or a wrong |Aut(S)| changes the sum.
- `sampler.c`: random local search in Q7 (remove 1-4 vertices, refill at random) started from
  listed classes; every set it visits in the target window is canonicalised and looked up.

## 8. Results of the checks

All on the final build; logs in `out/validation/`.

- **canon** (`check_canon.py`, `out/validation/canon_tests.txt`): all 65,536 subsets of Q4
  (402 orbits, 402 distinct canonical forms, orbit membership by brute-force union-find agrees
  exactly with equality of canonical forms, every canonical form equals the brute-force
  smallest image); random sets (a third of them random snakepits) of Q4 (1000), Q5 (1000),
  Q6 (600) and Q7 (60 + 300): canon(S) equals the brute-force smallest image, canon(gS) =
  canon(S) for a random automorphism g, and canon(S) = canon(T) exactly when a brute-force
  search over all automorphisms finds T in the orbit of S (about half of the pairs were
  equivalent). Brute force also confirms the canonical form and |Aut(S)| of all 361 classes
  of `enum7 57 4 11`, of 2,500 random classes of `enum7 56 4 11` and of 5,000 random classes
  of `enum6 27 14`.
- **Orbit-stabiliser, Q3-Q5, all v and k** (`validate_small.sh`, `out/validation/small_checks.txt`):
  every (v,k) row agrees (11, 33 and 116 rows; Q5 has 20,594 classes and 64,233,113
  labelled snakepits), also with `labcount_simple`; seven windows of k in Q5 (testing the
  component bound); base dimension 1 and 4 give identical class lists for Q3, Q4, Q5 and for
  four windows of Q6.
- **Q6**: `enum6 27 14` against the rooted count (L = 2, 4 pieces, 188 s): all 54 (v,k) rows
  agree, 10,118,949,840 labelled sets (`out/validation/lab6_27_14/`). All classes of Q6 with
  v >= 27 and any k (the parent list of `enum7 54..57`): all 98 (v,k) rows agree
  (rooted L = 2 for k <= 26 plus a plain count for k >= 27; `out/validation/lab6_27_all/`).
- **Q7**: v >= 59, 4 <= k <= 11 against the rooted count (L = 4, 138 s): 376,320 labelled sets
  on both sides (`out/validation/lab7_59_4_11/`). The rooted count for v >= 58 was projected
  at about 37 CPU-minutes and v >= 57 at several hours, so they were not run.
  `sampler` (local search from 4,400 random classes of `enum7 56 4 11`) visited 108,519
  distinct classes with v >= 56 and 4 <= k <= 11; every one is in the list
  (`out/validation/sampler_coverage_v56.txt`). `merge.py` found no repeated canonical form in
  the 123,482 classes of `enum7 56 4 11`.

## 9. Runs and projections (Apple M2, one core, `nice -n 19`, `/usr/bin/cc -O3`)

| Target | Classes | CPU | Output |
|---|---|---|---|
| `enum6 27 14` | 240,515 | 2.2 s | `out/enum6_27_14/` |
| `enum7 57 4 11` | 361 | 38.8 s | `out/enum7_57_4_11/` |
| `enum7 56 4 11` | 123,482 | 274.8 s (2 pieces) | `out/enum7_56_4_11/` |

`enum7 54 4 11` (parents: 245,853 classes of Q6 with v >= 27) and `enum7 55 4 11` (24,326
parents with v >= 28) were projected two ways:
- Random pieces of the split actually used on a cluster (`project.py`, pieces drawn without
  replacement, seed fixed): 54 with M = 2000, 20 pieces: mean 8.9 s per piece (max 30 s),
  total 4.9 CPU-hours (95% interval 3.5-6.4 h); 55 with M = 1000, 20 pieces: mean 1.5 s,
  total 0.42 h (0.35-0.50 h). Class counts from random pieces are too skewed to be useful
  (a few parents produce most classes).
- By parent size |A| (`strata.py`): every parent with |A| >= 30 measured, random samples of
  the others (54: 600 of size 27, 300 of 28, 120 of 29; 55: 400 of 28, 150 of 29):
  54: 4.1 CPU-hours (+- 0.3 h), 8.8e7 classes (+- 2.1e7); 55: 0.51 h (+- 0.05 h), 4.7e6
  classes (+- 0.7e6). Details in `out/proj54_strata/projection.txt`,
  `out/proj55_strata/projection.txt`.

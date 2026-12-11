# What did not work

Kept as we go, with the evidence for each item.

- **Parity bounds with Glucose** (10 Dec 2026). These are the even/odd balance constraints adapted from Kunt, Koch
  and Park's eq. (12). On sub-case n7k04.E55.c6.kA3.eA25 on the Mac, Glucose with the parity bounds did not finish in
  900 s; without them the same set-up proved it in 169 s. On the easiest screening sub-case on Fab they made no
  difference (112 s against 113 s). The constraints are valid; they just slow the search down.
- **Exact-row bounds on every 4- and 5-dimensional subcube** (10 Dec). On the easiest screening sub-case
  (n7k04.E53.c6.kA7.eA24) Glucose took 554 s with them, against 113 s without (Fab smallspot), and 22 s against 7 s on
  the Mac. They add 1.27 million clauses to a 0.76-million-clause formula.
- **A second-level split of half A** (10 Dec). This is the same counting split, one level down: about 200 pieces per
  sub-case, solved in turn in one solver.
  - On the easiest screening sub-case it took 211 s, against 113 s unsplit.
  - On n7k04.E55.c6.kA3.eA25 (169 s unsplit on the Mac) it finished only 5 pieces in 900 s, each taking 20–280 s.
  - The pieces are not much easier than the whole sub-case.
- **Tie-breaking for coordinate swaps** (10 Dec). This is a lex-leader constraint whenever two directions carry the
  same number of edges. On n7k04.E55.c6.kA3.eA25 on the Mac:
  - Glucose did not finish in 600 s, against 169 s without it;
  - CaDiCaL 1.9.5 took 137.6 s, against 137.9 s without it.
  - It is valid (all 28 tests of the exact n = 5 row pass) but brings nothing.
- **Merging half-swapped mirror tuples (invalid; not used)** (10 Dec). This would take k = 2..21 from 3,315 sub-cases
  to 1,677. It is wrong here. The v2/v3 encoding has already used the translation along coordinate 0: it fixes an end
  of the pit at vertex 0, which lies in half A, and adds the translation lex-leader. So halves A and B are not
  interchangeable, and swapping them again would drop real cases.
- **Domination clauses (candidate from the reduction hunt; not adopted)** (10 Dec). If L(8, k+1) <= 104 is already
  known, every snakepit with k components and exactly 105 edges is dominating: a vertex with no pit neighbour could be
  added as an isolated vertex, giving k+1 components and 105 edges. One clause per vertex. On one k = 20 sub-case
  (n8k20.E105.c12.kA19.eA45, Kissat, Mac): 198.6 s with the clauses vs 160.9 s without (both UNSAT).
- **A censoring-aware linear fit as a difficulty predictor** (11 Dec). Tobit regression of log solve time on eight
  numbers known before solving (slack and vertex room of each half, crossing edges, k, free variables, CPU type),
  tested on held-out k = 17..21: Spearman 0.46 against 0.27 for the slack rule, but it put 24 of the 68 slowest
  sub-cases in its predicted slowest group, against 26 for slack, so it failed the success rule fixed in advance.
  A depth-3 tree on the same numbers did much better (Spearman 0.94, 53 of 68); see `predict_baseline.md`.
- **Free-variable counts after propagation as a feature** (11 Dec). Unit propagation of a sub-case's counts fixes
  no vertex variable in any of 373 Q8 sub-cases (all 256 stay open), so the count carries no information.
- **No-isolated-vertex clauses (`noiso`) at n = 8** (11 Dec). Paired test on 16 depth-5 pieces of a k = 3 sub-case,
  Kissat, 2 h, AMD EPYC 9R14: neither noiso nor the plain model solved any piece, so no gain could be shown (the three
  faster n = 7 pairs were not confirmed). It is also unusable for a top-down partial result, since the clauses for k
  rest on L(8, k-1) <= 104.

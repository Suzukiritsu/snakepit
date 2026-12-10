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

# Protocol: shape of the solve-time distribution over the Q8 sub-cases

Written 10 Dec 2026 before the analysis is run. Already seen when writing it: per-k counts, medians and maxima of the
Kissat times for k = 21, 20, 19 (the progress checks); no histogram, no test.

## Question

Fagan, Tarquini et al. ("two-hump" paper, arXiv 2606.21611) report that instances in their search problems are
"either trivially solvable or effectively impossible", with few hard-but-solvable ones in between. Do the sub-cases
of our Q8 split behave like that for a SAT solver, or are their times spread over one broad range?

## Data

- All first-pass runs: model v3, Kissat 4.0.4 (PySAT 1.9), unit clauses, one core, 14,400 s limit, exact-E
  sub-cases (E = 105) of k = 2..21 with the paper's L(7, 9..16) = 48. One time per sub-case (the first finished
  run if a sub-case ran twice; the cost-sample repeats are kept apart and used only for the noise check below).
- Node type and CPU model per run (Fab smallspot: AMD EPYC 9R14 and Intel Xeon Platinum 8375C nodes).
- Kept apart, for comparison only: the CaDiCaL second check of the same sub-cases, and the Q7 measurement
  (`speedup_protocol.md`).

## Analysis

1. Histogram of log10(seconds) in bins of 0.25 decades, for all sub-cases and per CPU model; time-outs shown as
   their own bar at the limit.
2. On log10(seconds) of the finished sub-cases: fit normal mixtures with one and with two components (EM, 20 random
   starts, seed 20261210) and compare BIC; for the two-component fit, Ashman's D = sqrt(2) |m1 - m2| /
   sqrt(s1^2 + s2^2), a standard separation measure (D > 2 means the two components are clearly apart).
3. Called **two-humped** only if all four hold: the time-out share is below 5% (so censoring cannot create or hide
   a hump); the two-component BIC is lower by at least 10; Ashman's D > 2; and the emptiest bin between the two
   highest bins holds fewer than half as many sub-cases as the lower of those two. Otherwise the result is described
   plainly (for example "one broad range from X s to Y s, with a tail to Z s").
4. Noise check: for sub-cases run twice (production and cost sample), the ratio of the two times, by CPU-model pair.

## Rival explanations to name in any write-up

- Node mix: two CPU models with different speeds can make two humps by themselves (hence step 1 per CPU model).
- Solver randomness: one run per sub-case; step 4 measures run-to-run spread.
- Time-limit censoring: handled by the 5% rule.
- Selection: exact-E removed the E > 105 sub-cases; the split itself creates sub-cases by counts, so a hump may
  reflect how the split is cut rather than the problem.

Only measured statements go into the email or README; no claim that the pattern supports or contradicts the
two-hump paper beyond what step 3 allows.

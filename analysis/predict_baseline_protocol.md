# Protocol: a simple difficulty baseline for Q8 sub-cases

Question: from numbers known before solving, can a simple rule rank which sub-cases of the Λ(8) = 104 proof will be
slow, on values of k it was not fitted on? Committed before any model is fitted or any metric computed. Runs on the
MacBook from data already collected; no new Fab job.

## Data

- **Q8 set.** `analysis/train/runs.jsonl` (format in `analysis/train/README.md`) as downloaded at the start, plus a
  snapshot of the tasks running at that moment (job, array index, elapsed time, mapped to sub-case ids through the
  run lists). Rows: n = 8, whole sub-cases only (`depth` 0), config `v3`, solver `kissat404`, time limit at least
  T0 = 14,400 s. Pieces of split sub-cases are left out, so no sub-case is seen twice. Runs with a 7,200 s limit (the
  cost-estimate samples) are left out so that every included run could have reached T0.
- **One row per sub-case.** Observed time `t` = the time of a finished run (UNSAT; SAT would stop the analysis) if
  any; else censored. A sub-case is censored at T0 if it timed out at any limit >= T0, finished in t >= T0, or is
  running now with elapsed time >= T0 in its current attempt. A running sub-case with elapsed time < T0 and a
  queued one are left out (their time is unknown). If several runs finished, the shortest is used, with its CPU.
- **Target.** y = log10 min(t, T0) with a censoring flag. Every censored sub-case is known to be slower than every
  uncensored one (all uncensored times are < T0), so rank metrics treat the censored sub-cases as tied at the top,
  which is exact.
- **Second set (reference).** The 68 Q7 sub-cases of the source paper's L(7, 4) result (`proofs/cubes/v3_n7_k4.jsonl`),
  `v3` + `kissat404`, limit 7,200 s, so censored at T0 = 7,200 s. Slack there is against the Q6 bounds and room is
  32 - v.

## Features (all known before solving)

k, E (exact edge count), c0, kA, eA, vA, kB, eB, vB; slackA = U(kA) - eA and slackB = U(kB) - eB against the
split's Q7 bounds; roomA = 64 - vA, roomB = 64 - vB; fixed1, fixed0, free (vertex variables set to 1, set to 0 and
left open by unit propagation of the sub-case's counts); and CPU type (AMD or Intel) as a control.

## Models (simplest first; nothing else is fitted)

1. **Constant.** Every sub-case gets the same score: Spearman 0, and the predicted slowest 10% is a random set.
2. **Slack rule (no fitting).** Score = slackA + slackB; more total slack is predicted slower. Direction fixed here.
3. **Linear, censoring-aware (primary).** Tobit regression (normal errors, right-censored at log10 T0) of y on eight
   standardised numbers: slackA, slackB, roomA, roomB, free, c0, k, Intel (0/1). Fitted by maximum likelihood.
   Why censoring-aware rather than a "hard (> T0)" classifier: the metrics rank all sub-cases, and a classifier would
   throw away the order among the finished ones; Tobit uses the finished times as they are and the censored ones as
   "at least T0", without pretending T0 is their time.
4. **Tree (secondary).** A depth-3 regression tree on y with the same eight features, at least 20 sub-cases per leaf,
   censored values entered as log10 T0 (a simplification; the tree is reported, not used for the success test).

## Splits

- **Held-out k (primary):** fit on k >= 12, test on k <= 11. This asks whether the fit predicts the slow,
  few-component cases from the faster many-component ones. Reverse split (fit on k <= 11, test on k >= 12) reported
  too.
- **Random split (reference):** 70% fit / 30% test, seed 1, with each sub-case and its mirror image (halves A and B
  swapped: same k, E, c0 with (kA, eA) and (kB, eB) exchanged) kept on the same side.
- Q7 set: rule 2 and model 3 fitted on all Q8 rows, applied to the 68 Q7 sub-cases (a dimension-transfer check).

## Metrics (on each test set)

- **Spearman** rank correlation between score and observed time, censored tied at the top, ties averaged.
- **Top-10% recall:** H = the slowest 10% of the test set by observed time (if more than 10% are censored, H = all
  censored); P = the |H| sub-cases with the highest score (ties in score broken by a fixed random order, seed 1);
  recall = |H ∩ P| / |H|. A random order gets |H| / n on average.
- **Harrell's C** (share of comparable pairs ordered correctly, censoring-aware), as a check.
- Each reported next to models 1 and 2. A 95% bootstrap interval (2,000 resamples of test sub-cases, seed 1) for the
  Spearman difference between model 3 and rule 2.

**Success:** on the primary held-out split, model 3's Spearman exceeds rule 2's with the bootstrap interval of the
difference above 0, and its top-10% recall is not lower than rule 2's. Otherwise the result is that a simple fit does
not beat the slack rule on unseen k, and it goes on the did-not-work list.

## Other explanations checked in the write-up

1. **CPU type.** AMD and Intel nodes differ in speed, and the CPU mix can differ between k values. CPU is a control in
   model 3, and Spearman is also reported on AMD-only rows.
2. **Censoring.** The order among censored sub-cases is unknown. The censored share of each test set is reported; if
   it is large, the metrics mostly measure "finished within 4 h or not". Harrell's C is reported alongside.
3. **k-mix.** Solve time changes strongly with k, so a pooled correlation could come from k alone. Reported as well:
   the within-k Spearman (each k value of the test set separately, averaged with weights by size), and k alone as a
   reference score (fewer components predicted slower; not part of the success test).
4. **Leakage.** No pieces, one row per sub-case, mirror pairs kept together in the random split; held-out k keeps
   all of one k on one side.
5. **Selection.** Sub-cases still queued or running for less than 4 h are missing, and at small k these are the
   slowest. The held-out test set is therefore biased toward easier sub-cases; its size and censored share are
   reported, and the result is worded so it does not depend on the missing ones.

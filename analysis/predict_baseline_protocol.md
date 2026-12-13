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

## Amendment, 2026-12-11T02:03Z (after counting the data, before any fit or metric)

Reason: at the data snapshot (11 Dec 02:01 UTC) the current first pass had been running for 2 h 40 min, so no Q8
run had reached 4 h. With T0 = 14,400 s there would be one censored sub-case and no finished sub-case with k <= 16;
the k <= 11 test set would hold 1 finished and 50 still-running sub-cases. Only counts per k and per status were
looked at; no score, fit or metric. Changes:

1. **T0 = 7,200 s (2 h)** for Q8, so the cost-estimate runs with a 7,200 s limit are included and a sub-case running
   for at least 2 h in its current attempt counts as censored at T0. At the snapshot: 373 sub-cases, 114 censored
   (44 of them from running tasks). Running tasks have no recorded CPU: Intel is set to 0 for them (AMD is the
   majority) and they are left out of the AMD-only check.
2. **Held-out k becomes leave-one-k-out** over the k values with at least 20 finished sub-cases (k = 17, 18, 19, 20,
   21). For each such k, the models are fitted on every sub-case with a different k (k <= 16 included) and scored on
   that k. Metrics are computed within each held-out k and combined: Spearman as the mean weighted by the number of
   sub-cases; top-10% recall as total hits over total |H|; the bootstrap resamples within each k. This is the
   primary test; success is judged on it as before. The pooled Spearman over all held-out predictions is reported
   as well (it includes the k effect).
3. The original split (fit on k >= 12, test on k <= 11) is reported with its counts only while its test set is
   almost all censored.
4. **Pre-registered re-run:** the same script, unchanged, on a snapshot taken on Sun 13 Dec at about 12:00 UTC.
   There, if at least 50 sub-cases with k <= 11 have finished, the original split (fit on k >= 12, test on k <= 11,
   T0 = 7,200 s) is the primary test; otherwise leave-one-k-out again. A sentence for the email rests on the
   later run when it exists.

## Amendment 2, 2026-12-11T02:07Z (after the 11 Dec results; a confirmation test on new data)

On the 11 Dec snapshot the secondary tree ranked far better than the primary linear fit. That was found on those
data, so it is tested again on sub-cases it has not seen:
- **Data:** the Sunday snapshot (13 Dec, about 12:00 UTC), same rules (T0 = 7,200 s), keeping only sub-cases that
  are not among the 373 of the 11 Dec snapshot.
- **Scores:** the depth-3 tree fitted on all 373 sub-cases of 11 Dec, frozen (its structure is `tree_all_q8` in
  `predict_baseline_results.json` as committed with this amendment); the slack rule; a constant.
- **Metrics:** as above, within each k that has at least 10 new sub-cases, combined with weights by size.
- **Success:** the bootstrap 95% interval of the tree-minus-slack Spearman difference lies above 0, and the tree's
  slowest-10% hits are at least the slack rule's. Fewer than 50 new sub-cases: reported as too few to test.

## Amendment 3, 2026-12-13T16:54Z (after seeing the 13 Dec confirmation data)

The snapshot was taken at 16:44 UTC; no run record was written after 12 Dec 23:24 UTC, so it holds the same data as
one taken at 12:00. In it, every new sub-case with k = 2, 3 or 4 (142 of 386) was censored at 2 h. A group in which
every sub-case is censored has no order: Spearman is undefined there (the slack rule's value is NaN, the tree's and
the constant's are 0), every score gets the same slowest-10% hits, and the size-weighted Spearman and its bootstrap
interval become undefined, so the success rule cannot be evaluated as written.
- **Change:** groups in which every sub-case is censored are left out of the metrics and listed as such.
- **Reported with it:** the result as registered (undefined, so the success rule is not met by its letter), next to
  the amended result.
- **Added check, not part of the success rule:** from 11 Dec 03:25 UTC the pending whole runs of k = 13..18
  sub-cases with no full half were cancelled and those sub-cases split instead, while full-half sub-cases kept their
  whole runs, so most new sub-cases at those k have a full half. Tree and slack Spearman are also given within
  full-half sub-cases only, so the separation between full-half and no-full-half sub-cases plays no part.

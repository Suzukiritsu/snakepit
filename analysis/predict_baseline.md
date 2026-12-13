# A simple difficulty baseline for Q8 sub-cases

Can numbers known before solving tell which sub-cases of the Λ(8) = 104 proof will be slow, on values of k the fit
has not seen? Protocol: `predict_baseline_protocol.md` (committed before any fit, with an amendment made from data
counts only). Code: `predict_baseline.py`; numbers: `predict_baseline_results.json`. Data: every Q8 sub-case with a
Kissat result or still running at the snapshot of 11 Dec 2026, 02:01 UTC.

## Result

On sub-cases whose k was left out of the fit, a depth-3 tree on the sub-case's counts ranks solve times far better
than the slack rule: Spearman 0.94 against 0.27, and 53 of the 68 slowest sub-cases fall in its predicted slowest
group, against 26 for the slack rule. The tree's splits are on two numbers, how many vertices each half uses. The
primary model, a censoring-aware linear fit, ranks better than slack (Spearman 0.46) but finds fewer of the slowest
cases (24 of 68), so by the rule fixed in advance it is **not** a success.

Frozen and tested on 386 sub-cases it had not seen (13 Dec), the tree again ranked far better than the slack rule on
the 244 of them with k = 13 to 18: Spearman 0.87 against 0.06, and 18 against 9 of the 34 slowest. As registered,
that test could not be scored, because every new sub-case with k = 2 to 4 was censored at 2 h; with those groups left
out (amendment 3) it passes ([confirmation](#confirmation-on-new-sub-cases-13-dec)).

![On held-out k, a depth-3 tree ranks sub-cases by solve time far better than the slack rule](predict_baseline.png)

The data cover k = 17 to 21 almost alone: at the snapshot, sub-cases with k <= 16 had mostly not finished (10 finished
and 54 not done in 2 h). What holds below rests on those five values of k.

## Data

373 Q8 sub-cases, one row each. A sub-case counts as finished if a Kissat 4.0.4 run proved it in under 2 h
(T0 = 7,200 s), and as censored at 2 h if a run timed out or the current attempt has been running for at least 2 h
(114 censored, 44 of them still running). Every censored sub-case is slower than every finished one, so rank metrics
put the censored ones tied at the top.

| k | 2–9 | 10 | 11 | 12–16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|---|
| finished | 0 | 1 | 0 | 9 | 16 | 20 | 49 | 93 | 71 |
| censored at 2 h | 39 | 5 | 7 | 3 | 9 | 13 | 26 | 12 | 0 |

## Held-out k (primary test)

For each k from 17 to 21, the models were fitted on all sub-cases with a different k and scored on that k. Metrics
are computed within each k and combined (Spearman weighted by size; top-10% recall = hits over the 68 slowest).

| model | Spearman | slowest 10%: hits / 68 | Harrell's C |
|---|---|---|---|
| constant | 0 | 19.7 (chance) | 0.50 |
| slack rule (slackA + slackB) | 0.27 | 26 | 0.59 |
| linear fit, censoring-aware (primary) | 0.46 | 24 | 0.67 |
| depth-3 tree (secondary) | **0.94** | **53** | **0.88** |

The bootstrap 95% interval for the Spearman difference is 0.08 to 0.29 (linear fit minus slack) and 0.57 to 0.77
(tree minus slack). Per held-out k, the tree's Spearman is 0.94, 0.96, 0.97, 0.95 and 0.90 for k = 17 to 21; the
slack rule's lies between 0.15 and 0.34.

**Success rule:** the linear fit beats slack on Spearman but not on the slowest 10% (24 against 26 hits), so it fails.

## What the tree found

The tree first asks whether a half uses all 64 vertices the split allows it (vA = 64 or vB = 64):

| group | sub-cases | finished in under 2 h | median time of the finished |
|---|---|---|---|
| only half A has 64 vertices | 85 | all | 331 s |
| only half B has 64 vertices | 84 | all | 662 s |
| both halves have 64 | 9 | all | 394 s |
| neither half has 64 | 195 | 81 | 3,346 s |

All 114 sub-cases not done in 2 h are in the last group. Within it, the tree's next split is on how many vertices
half A is short of 64 (one, or two and more), and this still ranks: on held-out k, among sub-cases with no full half,
the tree's Spearman is 0.76 against 0.05 for the slack rule (138 sub-cases, 60 censored). Why sub-cases with a full
half A are about twice as fast as those with a full half B was not checked.

## Other checks

- **CPU type.** On AMD rows only (250 sub-cases), held-out Spearman: tree 0.94, linear 0.53, slack 0.27.
- **Censoring.** On finished sub-cases only (249), held-out Spearman: tree 0.93, linear 0.46, slack 0.27. So the
  tree's ranking does not come only from separating "done in 2 h" from "not done".
- **Mixing k.** The main metrics are computed within each k. Pooled over the five held-out k values: tree 0.94,
  linear 0.58, slack 0.29; k alone (fewer components predicted slower) 0.33.
- **Leakage.** One row per sub-case, no split pieces, and a held-out k is never in the fit. Random 70/30 split, with
  each sub-case kept on the same side as its mirror (halves swapped), for reference: tree 0.97, linear 0.67, slack
  0.56, k alone 0.45 (112 test sub-cases).
- **Q7.** Fitted on all Q8 sub-cases and applied to the 68 Q7 sub-cases of the source paper's L(7, 4) result:
  linear 0.54, tree 0.59, slack 0.18 (Spearman), but the tree finds only 4 of the 18 sub-cases not done in 2 h
  (slack 7, linear 9). Why the tree transfers worse on this measure was not checked.
- **Free counts.** Unit propagation of a sub-case's counts fixes no vertex: all 373 sub-cases have 256 open vertex
  variables, so this feature carries no information.

## Confirmation on new sub-cases (13 Dec)

The tree fitted on all 373 sub-cases above was frozen and scored on the sub-cases that got a Kissat result after the
11 Dec snapshot, under the same rules (amendment 2). Its splits are on the room left in each half (64 minus the
vertices it uses) and, in one branch, on c0, the number of edges between the two halves. Code
`predict_confirm.py`, numbers `predict_confirm_results.json`, data `train/snapshot_20261213T1644Z_q8d0.tgz` (the Q8
rows the test reads). The snapshot was taken on 13 Dec at 16:44 UTC; no run record was written after 12 Dec 23:24
UTC, so it holds the same data as the planned 12:00 snapshot. 386 sub-cases are new, 156 of them censored at 2 h.

As registered, the test cannot be scored. Every new sub-case with k = 2, 3 or 4 (142 of the 386) was censored, so
those groups have no order: their Spearman is undefined, and so is the combined bootstrap interval, so the success
rule is not met by its letter. Amendment 3, made after seeing this, leaves out groups in which every sub-case is
censored. On the remaining 244 sub-cases (k = 13 to 18):

| score | Spearman | slowest 10%: hits / 34 | Harrell's C |
|---|---|---|---|
| constant | 0 | 6.0 (chance) | 0.50 |
| slack rule (slackA + slackB) | 0.06 | 9 | 0.52 |
| frozen tree | **0.87** | **18** | **0.80** |

The bootstrap 95% interval for the tree-minus-slack Spearman difference is 0.67 to 0.94, and the tree's hits exceed
the slack rule's, so the amended test is a success. Per k, the tree's Spearman is 0.84, 0.86, 0.84, 0.88, 0.96 and
0.90 for k = 13 to 18; the slack rule's lies between -0.11 and 0.24. At k = 13 to 15, where every new sub-case
finished, the tree finds few of the slowest: 2 of 4, 1 of 6 and none of 7 (slack rule: 1, 1 and 1).

The groups the tree puts these sub-cases in repeat the 11 Dec pattern:

| tree leaf | sub-cases | censored | median time |
|---|---|---|---|
| half A has 64 vertices, two leaves | 55 and 60 | 0 | 270 s and 310 s |
| only half B has 64 vertices | 114 | 0 | 617 s |
| neither half has 64 | 15 | 14 | over 2 h |

Two other explanations were checked:
- **Which sub-cases got whole runs.** From 11 Dec 03:25 UTC, the pending whole runs of k = 13 to 18 sub-cases with no
  full half were cancelled and those sub-cases split instead, so 229 of the 244 have a full half. Within the
  full-half sub-cases alone, the tree's Spearman is still 0.84 to 0.88 per k (slack rule: -0.06 to 0.23): there its
  ranking comes from which half is full and from c0, not from separating full from not full.
- **Processor.** 234 of the 244 ran on AMD EPYC 9R14; on those alone, the tree's Spearman is 0.84 to 0.96 per k
  (slack rule: -0.11 to 0.24).

Still untested: the order among sub-cases with no full half (15 here, 14 of them censored), and every k <= 12.

## Limits

- **Small k is not covered.** No sub-case with k <= 9 has a half with 64 vertices (at k = 10, 11: 4 and 12 of about
  240), so the tree's first split does not separate them, and their order among themselves is untested: almost none
  had finished at the snapshot, and all 142 new k = 2 to 4 sub-cases of 13 Dec were censored at 2 h.
- **2-hour censoring.** Beyond 2 h the order is unknown; 114 of 373 sub-cases are only known to exceed it.
- **The confirmation needed an amendment.** The frozen tree passed on new sub-cases only after amendment 3 left out
  the all-censored k = 2 to 4 groups; as registered, the test could not be scored.

## A sentence the email could use

Only on the conditions above (sub-cases solved so far, k = 13 to 21; small k untested):

> On the sub-cases solved so far, a small decision tree on a few counts per sub-case, fitted on other values of k,
> picked out 53 of the 68 slowest ones, and frozen, it ranked 244 later sub-cases with Spearman 0.87 (0.06 for the
> slack rule), so I think there is structure a learned splitter could use.

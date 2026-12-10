# Cost of the rest of Λ(8) = 104: protocol for the estimate

Fixed on 10 December 2026, before the sample runs.

## What is estimated

The core-hours needed to prove L(8, k) ≤ 104 for every k = 2, ..., 17. The split uses the paper's values
L(7, 9..16) = 48 (arXiv 2607.15270 v3, App. D.1–D.2; `cube3.py --q7tail48`). With them, k = 2..17 has 7,240
sub-cases; the lists are `proofs/cubes/v3t_n8_k*.jsonl`, each checked by `cubecheck3.py --q7tail48`.

## Sample

60 sub-cases drawn uniformly from the 7,240 by Python's `random.Random(20261212).sample`. They are listed in
`proofs/bench4/est60.txt`.

## Runs

- The production set-up: model v3, Kissat 4.0.4 (PySAT 1.9), sub-case as unit clauses.
- One core per sub-case on partition `smallspot`. Host and CPU model are recorded.
- Limit 7,200 s.

## Estimate

- Total = 7,240 × (mean sample time), with each time-out counted at the limit. If any sub-case times out, the total
  is a lower bound.
- The 95% interval comes from 10,000 bootstrap resamples of the 60 times.
- The share of time-outs is reported with its exact binomial 95% interval.
- The second-solver check is reported separately: its cost is taken as equal to the first run's, unless measured.

## Switching value for the email

The estimate is stated with the allocation it would take: "at the measured speed the rest needs about X core-hours"
(a lower bound if any sample time-outs). If time-outs are frequent, the statement says how many and does not give a
single figure.

## Other explanations, written down before the runs

- **Node speed varies between spot instances.** Hosts are recorded.
- **Time-limit censoring makes the total a lower bound.** Stated as such.
- **Sampling error with 60 draws.** Shown by the bootstrap interval.
- **The order of k is ignored.** Small k may be harder; the per-k counts are shown.

## Changes before any result of the sample was seen (10 Dec, ~22:38 UTC)

- **Target population** is now the 3,045 sub-cases with E = 105 for k = 2..17 (exact-E reduction, adopted by Zefan
  the same evening; `cube3.py --exactE`, checked by `cubecheck3.py --q7tail48 --exactE`). Reason: only these will be
  run. Effect: the 28 E = 105 cases of the original 60 remain a uniform sample of the new population (a uniform sample
  conditioned on membership); the 32 E > 105 cases are no longer part of the estimate.
- **Top-up**: the 27 E > 105 tasks that had not started (array indices 12, 13, 17–21, 24–26, 31, 34, 37, 41–43,
  45–47, 49, 52–54, 56–59 of job 335872927) were cancelled and replaced by 27 further uniform draws, without
  replacement, from the 3,017 E = 105 sub-cases not already sampled (seed 20261213; `proofs/bench4/est105b.txt`, md5
  5d327a29…; job 335873227, same solver, limit, partition and memory as the original sample). The estimate uses all
  55 E = 105 cases: projected Kissat core-hours = 3,045 × mean time, with the same bootstrap and time-out rules as
  above. The five E > 105 cases already running are reported separately and not used.

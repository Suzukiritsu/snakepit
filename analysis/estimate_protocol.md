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

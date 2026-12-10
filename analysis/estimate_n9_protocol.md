# Protocol: crude cost of the same split at n = 9 (written before any n = 9 run)

Question: how far is Λ(9) = 208 from the brute-force method that is settling Λ(8) = 104?

- Split: the v3 split along the least-used coordinate, exact-E at E = 209, with the half bound
  U(8, j) = min(104, 128 - j). The 104 is Λ(8) = 104, assumed here (it is the Q8 result still being checked); the
  128 - j is the forest bound L(8, j) + j <= 128. This gives 155,720 sub-cases (k = 1..47).
- Sample: 12 sub-cases drawn uniformly (seed 20261214; `proofs/cubes/n9_sample12.jsonl`, `proofs/bench4/n9s.txt`).
- Solver and limit: model v3, Kissat 4.0.4 through PySAT, unit clauses, one core each, 7,200 s, Fab smallspot nodes
  with 16 GB (`--mem-per-cpu 12G`); node and CPU model recorded per run.
- Metric: number solved within 2 h and their times. A time-out counts as 7,200 s, so the projected total
  155,720 × mean is a lower bound if any time out. If all 12 time out, the report says only that each sampled
  sub-case needs more than 2 h, so the split needs more than 311,000 core-hours (155,720 × 2 h), and that the
  exact-share 95% interval for sub-cases solvable in 2 h is [0, 26%].
- No claim about any n = 9 value follows from this sample.

## Change before any result (10 Dec, 23:15 UTC)

The first submission (job 335873332) failed in the model build for every case (KeyError: the subcube limit table
had no entry for 8-dimensional subcubes, which the n = 9 model needs). The table now has Λ(8) <= 104, the same
assumption as the half bound above; n = 8 runs never read it. Resubmitted unchanged otherwise.

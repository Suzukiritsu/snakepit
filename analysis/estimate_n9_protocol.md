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

## Change before any result (10 Dec, 23:12 UTC)

The first submission (job 335873332) failed in the model build for every case (KeyError: the subcube limit table
had no entry for 8-dimensional subcubes, which the n = 9 model needs). The table now has Λ(8) <= 104, the same
assumption as the half bound above; n = 8 runs never read it. Resubmitted unchanged otherwise.

## Result (11 Dec 2026, 01:20 UTC; job 335873373, all 12 on Xeon Platinum 8375C, smallspot 16g nodes)

| Sub-case | Result | Kissat time |
|---|---|---|
| n9k08.E209.c18.kA9.eA95 | time-out | > 7,200 s |
| n9k10.E209.c21.kA19.eA93 | time-out | > 7,200 s |
| n9k11.E209.c21.kA12.eA90 | time-out | > 7,200 s |
| n9k12.E209.c16.kA18.eA103 | time-out | > 7,200 s |
| n9k13.E209.c12.kA16.eA97 | time-out | > 7,200 s |
| n9k17.E209.c21.kA11.eA101 | time-out | > 7,200 s |
| n9k21.E209.c16.kA26.eA99 | time-out | > 7,200 s |
| n9k24.E209.c14.kA17.eA97 | time-out | > 7,200 s |
| n9k24.E209.c18.kA25.eA103 | UNSAT | 3,253 s |
| n9k26.E209.c14.kA25.eA94 | time-out | > 7,200 s |
| n9k39.E209.c11.kA17.eA104 | time-out | > 7,200 s |
| n9k39.E209.c21.kA43.eA85 | UNSAT | 3,031 s |

Two of 12 solved within 2 h (exact 95% interval for the share solvable in 2 h: 2% to 48%). With time-outs counted at
7,200 s the sample mean is 6,524 s, so the whole split needs at least 155,720 × 1.81 h ≈ 282,000 core-hours, a lower
bound (ten of the twelve are censored). The model has 9.6 million variables and 23.5 million clauses; building it
takes 15-28 s. Nothing about any n = 9 value follows from this sample.

# Speed-up measurement: protocol

Fixed on 10 December 2026, before the measurement runs below. Changes made after seeing data are listed at the end,
each with its reason and its effect on the result.

## Question

How much faster is a candidate encoding and solver set-up than the published one (model v3, `src/cell_bound3.py`,
with Glucose 4.2) at proving the sub-cases of a known result?

## Benchmark

All 68 sub-cases in `proofs/cubes/v3_n7_k4.jsonl`. They come from the model-v3 split of the source paper's Q7 result
L(7,4) ≤ 52, which states that no snakepit in Q7 with 4 components has 53 or more edges. Each sub-case has a known
answer (UNSAT). No sub-case is dropped.

## Set-ups

- **Baseline**: the published set-up. Model v3 with the lex-leader constraints, Glucose 4.2 through PySAT 1.9, and the
  sub-case given as assumptions (`src/bench4.py --config v3 --solver glucose42 --units assume`).
- **Candidate**: one set-up from `src/bench4.py`, chosen from the exploratory screening jobs 335872051 and 335872129
  (10 sub-cases, 30-minute limit) by this rule: the lowest total screening time, with time-outs counted at 1,800 s;
  ties go to fewer time-outs, then to the simpler set-up. The choice and its screening numbers are recorded below
  under "Candidate" before the measurement is submitted. The screening jobs only choose the candidate. They are not
  the result.

## Runs

- Each sub-case is solved in a fresh process, one core, for both set-ups. A forked child solves; the parent kills it
  at the limit.
- Partition `smallspot` only, the same node type for both set-ups. The host name of every task is recorded in its
  result line, and the node type is read from it (`smallspot-dy-small-1cpu-8g-*` or `-16g-*`).
- Both set-ups run in the same job submission, so both see the same pool of nodes.
- Time limit: 7,200 s of solve time per sub-case, the same as the published run. The build time is recorded separately.

## Metrics

1. The number of sub-cases proved within the limit, out of 68.
2. Total core-hours, with each time-out counted at the limit. While time-outs remain, this is a lower bound on the
   true total.
3. The median and the maximum time per sub-case.
4. The per-sub-case ratio of baseline time to candidate time, and the list of sub-cases where the candidate is
   slower.
5. For a split set-up, total work counts every piece, plus the time to enumerate the pieces.

## What counts as a real speed-up

Both of these must hold:

- the candidate's total is at most half the baseline's total in the same submission;
- the candidate proves at least as many sub-cases as the baseline.

When the baseline has time-outs and the candidate has none, the ratio of totals is a lower bound on the speed-up and
is reported as "at least". When both have time-outs, the counts and totals are reported, with no single factor.

## Other explanations, written down before the runs

- **Node speed.** Spot nodes of the same type should be close in speed, but cloud instances vary. Host names are
  recorded. If time allows, five fast sub-cases are re-run to size the noise.
- **Run-to-run noise.** The solvers are deterministic for a fixed input, so variation comes from the hardware.
- **The split moves work around.** All pieces and the enumeration are counted (metric 5).
- **An unsound constraint makes UNSAT too easy.** The candidate is validated before any claim:
  - every witness of the source table satisfies the new constraints;
  - the row clauses are exact on random vertex sets;
  - on the exact rows n = 5 and 6, it is SAT at the exact value and UNSAT one above;
  - on Q7 it is SAT at the known L(7,k) for k = 1 to 16 (`proofs/tests_v3.txt`).
- **Censoring at 2 h.** Time-outs are never counted as solved, and the distribution of times is not called
  two-humped unless the censoring is dealt with.

## Candidate

(filled in from the screening, before the measurement is submitted)

## Changes after seeing data

(none yet)

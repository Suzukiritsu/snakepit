# Training data for a learned case splitter

Every solver run of the Λ(8) = 104 proof, joined with the sub-case it solved, and every look-ahead split with the
decision made at each node. The aim is data from which a model could learn to predict a sub-case's solve time and to
choose split vertices; no model is trained here.

Built on Fab from `~/snakepit` by

```
venv/bin/python analysis/train/features.py *.txt     # propagation features, incremental
venv/bin/python analysis/train/collect.py             # runs.jsonl and tree_leaves.jsonl, rebuilt each time
```

Both read the run lists (`*.txt`, one run per line: `CUBES ID CONFIG SOLVER UNITS LIMIT OUT [FLAGS]`, the format
`bench4.sh` reads), the sub-case rows in `CUBES`, and the records `bench4.py` appends to `OUT`.

## Sub-cases

Q8 is cut along its last coordinate into two copies of Q7, half A and half B. A pit with `k` components and `E`
edges is described by its counts in each half: `vA, eA` (vertices and edges in A), `vB, eB`, and `c0`, the number of
pit edges that cross between the halves. Each half is a forest, so it has `kA = vA - eA` and `kB = vB - eB`
components; each crossing edge joins two of them, so `k = kA + kB - c0` and `E = eA + eB + c0`. A sub-case fixes
`(E, c0, eA, vA, eB, vB)`; its id reads `n8k03.E105.c12.kA8.eA46`. The model is the SAT encoding of "an induced
linear forest in Q8 with exactly these counts"; the proof needs every sub-case with `E = 105` unsatisfiable.

A piece is a sub-case with a cube added: a list `[[vertex, 0/1], ...]` of vertex variables fixed by a look-ahead split
(`src/cube3_la.py`). Its id is the sub-case id, a dot and the path to its leaf (tree format below).

## runs.jsonl

One line per run record; a run listed but with no record yet (queued, running, or stopped before the end) appears
once with `result: null`. Spot runs that are preempted are requeued and start again from zero, so only finished
runs have records.

| field | meaning |
|---|---|
| `id`, `parent` | sub-case or piece id; `parent` is the sub-case a piece was split from (null for a sub-case) |
| `n, k, E, c0, kA, eA, vA, kB, eB, vB` | the counts above (`E` is the sub-case's exact edge count, the `E` in its id) |
| `Ebound` | the edge threshold of the split the row came from (105: the split covers every pit with at least 105 edges) |
| `cube`, `depth` | the piece's cube and its length (empty and 0 for a sub-case) |
| `slackA`, `slackB` | `U(kA) - eA` and `U(kB) - eB`, where `U(j)` is the bound on L(7, j) the split uses: 50, 50, 50, 52, 51, 50, 49, 48 for j = 1..8 (exact), 48 for j = 9..16, `min(52, 64 - j)` beyond. A half with slack 0 must be an extremal forest of Q7 |
| `roomA`, `roomB` | `2^(n-2) - vA` and `2^(n-2) - vB` (the split requires `vA, vB <= 2^(n-2)`) |
| `fixed1`, `fixed0`, `free` | vertex variables set to 1, set to 0, and left open after unit propagation of the sub-case's counts and cube in the `v3` model (MiniSat 2.2 propagation, no parity units); from `features.jsonl` |
| `implied` | all literals (vertex and auxiliary) implied by that propagation |
| `config` | `v3` (the base model) or `noiso` (v3 plus "every chosen vertex has a chosen neighbour", valid for k >= 2 once L(8, k-1) <= 104 is proved, which is why the k values are proved in increasing order from L(8, 1) = 98) |
| `solver` | as `bench4.py` names it, `kissat404` (Kissat 4.0.4 through PySAT) for the first pass, `cadical195` (CaDiCaL 1.9.5 through PySAT) for the second check |
| `units` | how the sub-case's counts reach the solver: `clauses` (added as unit clauses) or `assume` (as assumptions) |
| `limit` | time limit in seconds |
| `result` | `UNSAT`, `SAT`, `TIMEOUT`, `ERROR`, or null (no record yet) |
| `time_s` | solve time in seconds, model build excluded; for `TIMEOUT` the time at which the run was stopped |
| `censored` | true for `TIMEOUT`: the true solve time is longer than `time_s` (right-censored) |
| `build_s` | time to build the model and units |
| `cpu`, `host` | CPU model string and node name. Node types: smallspot `small-1cpu-8g` = AMD EPYC 9R14, `small-1cpu-16g` = Intel Xeon 8375C; largespot c7a/m7a/r7a = AMD, r7i = Intel |
| `model_vars`, `model_clauses` | size of the encoding the solver saw |
| `list`, `flags`, `source` | the run list, extra flags, and the record file, for tracing |

Times from different CPU models are not directly comparable; keep `cpu` as a feature or compare within one type.

## features.jsonl

One line per id: `prop_ok` (false when propagation alone refutes it), `fixed1`, `fixed0`, `free`, `implied`, and
`vars` (variables in the `v3` model). One model is built per `(n, k, E)` and reused for its rows.

## Split trees: trees/<name>.tree.jsonl

One line per node, in the order the split visited them. Every line has `split` (the id that was split), `node` (its
path, `r` for the root), `depth` and `kind`.

A path is the root id's extension by steps: `+v` sets vertex `v` to 1 and `-v` sets it to 0 (a branch, one depth
level); `!+v` and `!-v` mark a forced step that uses no depth: at that node one value of `v` failed unit propagation,
so the leaf `...!+v` (or `!-v`) holding the failing value is refuted and the split continues from the other value.

| kind | fields |
|---|---|
| `branch` | `choice` (the vertex split on), `score` = `(dp + 1)(dn + 1)` of the choice, `nimp` (literals implied at the node), `nfree` (open vertex variables at the node), `cands` = `[[v, dp, dn], ...]` for every open vertex in index order, where `dp` and `dn` are the literals newly implied by `x_v = 1` and by `x_v = 0`. The choice is the first vertex with the highest score |
| `fix` | `v`, `failing` (the value whose branch failed), `nimp`, `nfree`, `scanned` = the candidates scored before `v` was reached |
| `leaf` | `status` (`open` = a piece sent to the solver, `refuted` = closed by propagation), `piece` (its id), and `both_fail` = `v` when both values of `v` failed |

Splits recorded so far: `k21_c10` (sub-case `n8k21.E105.c10.kA15.eA48`, depth 4), `k03_c12`
(`n8k03.E105.c12.kA8.eA46`, depth 5), `l2_1` to `l2_4` (the four longest `k03_c12` pieces split again at depth 3),
and every later re-split as `<tag>_<i>.tree.jsonl`.

## tree_leaves.jsonl

Every leaf of every tree file, with `tree` (the file name) and `runs`: the finished runs of its piece from
`runs.jsonl` (`config, solver, cpu, limit, result, time_s, censored`). A refuted leaf has no runs.

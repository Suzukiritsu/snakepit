# Second check

A second program redid the completion search (whether a heavy half completes to a 105-edge snakepit) and the listing of the heavy halves, for every $k$, with the same result. Three instances on which the second completion program reached its node limit were decided UNSAT by a third program, the SAT encoding of `src/cell_bound.py`.

| step | first pass | second check |
|---|---|---|
| k = 2: listing the heavy halves | `q7seeds2` (Proposition 6, Corollary 7) | `gen`, compared class by class |
| k = 2: completion | `complete_dfs5` | `solve` (64-bit counter build) |
| k = 3..23: listing | `gen` | `q7seeds2` + `gen canon`, compared class by class |
| k = 3..23: completion | `solve` | `complete_dfs5` |

## State

| k | listing compared | completion by the other program |
|---|---|---|
| 2 | agrees: 17,395,961 classes | done: 41,513,448 seeds, all UNSAT |
| 3 | agrees: 19,043,774 classes | done: all UNSAT |
| 4 | agrees: 3,947,172 classes | done: all UNSAT |
| 5 | agrees: 3,058,524 classes | done: all UNSAT |
| 6..23 | agrees: 733,594 classes | done: all UNSAT (3 instances by the SAT encoding, below) |

The second check used about 3,090 core-hours on Fab.

## Completion by complete_dfs5

| k | instances | UNSAT | SAT | LIMIT | CPU (s) | where |
|---|---|---|---|---|---|---|
| 3 | 19,043,774 | 19,043,774 | 0 | 0 | 3,491,147.1 | Fab |
| 4 | 3,947,172 | 3,947,172 | 0 | 0 | 2,117,914.6 | Fab |
| 5 | 3,058,524 | 3,058,524 | 0 | 0 | 3,310,508.1 | Fab |
| 6 | 175,228 | 175,228 | 0 | 0 | 356,270.1 | Fab |
| 7 | 122,499 | 122,499 | 0 | 0 | 249,996.5 | Fab |
| 8 | 92,616 | 92,616 | 0 | 0 | 40,866.8 | Fab |
| 9 | 43,821 | 43,821 | 0 | 0 | 34,874.0 | Fab |
| 10 | 144,182 | 144,180 | 0 | 2 | 213,639.4 | Fab |
| 11 | 44,165 | 44,164 | 0 | 1 | 88,568.6 | Fab |
| 12 | 81,793 | 81,793 | 0 | 0 | 50,307.2 | Fab |
| 13 | 12,524 | 12,524 | 0 | 0 | 8,534.7 | Fab |
| 14 | 13,813 | 13,813 | 0 | 0 | 2,603.4 | Fab |
| 15 | 1,325 | 1,325 | 0 | 0 | 181.0 | laptop |
| 16 | 1,199 | 1,199 | 0 | 0 | 48.0 | laptop |
| 17 | 193 | 193 | 0 | 0 | 6.5 | laptop |
| 18 | 152 | 152 | 0 | 0 | 5.3 | laptop |
| 19 | 53 | 53 | 0 | 0 | 0.9 | laptop |
| 20 | 16 | 16 | 0 | 0 | 0.1 | laptop |
| 21 | 10 | 10 | 0 | 0 | 0.0 | laptop |
| 22 | 3 | 3 | 0 | 0 | 0.0 | laptop |
| 23 | 2 | 2 | 0 | 0 | 0.0 | laptop |

The instance lists are the first pass's. Fab is LSE's Slurm cluster; the laptop is an Apple M2, one core. Output of `scripts/sc_check.sh`: `out/sc_k*.txt`.

## Listing compared, k = 2

`scripts/cmp_task.sh` canonicalises the first pass's seeds and `scripts/cmp_check.sh` compares them with `gen`'s classes in the $k=2$ window:

```
K=2: window classes 17395961 (repeated 0), seed classes 17395961, not snakepit 0, outside window 0, missing 0, extra 0
K=2: GENERATION AGREES: the seeds are exactly the classes in the window
```

So the 41,513,448 seeds of the first pass are exactly the 17,395,961 classes of the window, some of them several times.

## Listing compared, k = 3..5

`scripts/sc_list.sh` relists each window with `q7seeds2` and reduces the halves to classes by `gen canon`; `scripts/sc_cmp_check.sh` compares them with the first pass's `gen` lists:

```
K=3: window classes 19043774 (repeated 0), seed classes 19043774, not snakepit 0, outside window 0, missing 0, extra 0
K=3: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=4: window classes 3947172 (repeated 0), seed classes 3947172, not snakepit 0, outside window 0, missing 0, extra 0
K=4: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=5: window classes 3058524 (repeated 0), seed classes 3058524, not snakepit 0, outside window 0, missing 0, extra 0
K=5: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
```

So `q7seeds2` and `gen` list exactly the same classes in the windows $k=3,4,5$ (26,049,470 classes).

## Listing compared, k = 6..23

The same scripts relist the windows $k=6,\dots,23$, with the layer list of all classes of $Q_6$ snakepits with $v\ge28$ (`q6layers 28 32`, 24,326 classes; Corollary 7 for $6\le k\le23$): $k=6,\dots,15$ on Fab against the first pass's `gen` lists, $k=15,\dots,23$ on a laptop against the instance lists of the first pass.

```
K=6: window classes 175228 (repeated 0), seed classes 175228, not snakepit 0, outside window 0, missing 0, extra 0
K=6: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=7: window classes 122499 (repeated 0), seed classes 122499, not snakepit 0, outside window 0, missing 0, extra 0
K=7: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=8: window classes 92616 (repeated 0), seed classes 92616, not snakepit 0, outside window 0, missing 0, extra 0
K=8: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=9: window classes 43821 (repeated 0), seed classes 43821, not snakepit 0, outside window 0, missing 0, extra 0
K=9: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=10: window classes 144182 (repeated 0), seed classes 144182, not snakepit 0, outside window 0, missing 0, extra 0
K=10: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=11: window classes 44165 (repeated 0), seed classes 44165, not snakepit 0, outside window 0, missing 0, extra 0
K=11: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=12: window classes 81793 (repeated 0), seed classes 81793, not snakepit 0, outside window 0, missing 0, extra 0
K=12: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=13: window classes 12524 (repeated 0), seed classes 12524, not snakepit 0, outside window 0, missing 0, extra 0
K=13: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=14: window classes 13813 (repeated 0), seed classes 13813, not snakepit 0, outside window 0, missing 0, extra 0
K=14: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=15: window classes 1325 (repeated 0), seed classes 1325, not snakepit 0, outside window 0, missing 0, extra 0
K=15: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=16: window classes 1199 (repeated 0), seed classes 1199, not snakepit 0, outside window 0, missing 0, extra 0
K=16: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=17: window classes 193 (repeated 0), seed classes 193, not snakepit 0, outside window 0, missing 0, extra 0
K=17: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=18: window classes 152 (repeated 0), seed classes 152, not snakepit 0, outside window 0, missing 0, extra 0
K=18: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=19: window classes 53 (repeated 0), seed classes 53, not snakepit 0, outside window 0, missing 0, extra 0
K=19: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=20: window classes 16 (repeated 0), seed classes 16, not snakepit 0, outside window 0, missing 0, extra 0
K=20: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=21: window classes 10 (repeated 0), seed classes 10, not snakepit 0, outside window 0, missing 0, extra 0
K=21: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=22: window classes 3 (repeated 0), seed classes 3, not snakepit 0, outside window 0, missing 0, extra 0
K=22: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
K=23: window classes 2 (repeated 0), seed classes 2, not snakepit 0, outside window 0, missing 0, extra 0
K=23: SECOND CHECK: GENERATION AGREES: the two programs list exactly the same classes in the window
```

So `q7seeds2` and `gen` list exactly the same classes in every window $k=6,\dots,23$ (733,594 classes).

## Node-limit instances

`complete_dfs5` stops an instance after $10^{10}$ search nodes and reports LIMIT. This happened for three instances, all halves with 63 or 64 vertices; `solve` had answered each UNSAT in under 3 s. They were decided by a third program, the SAT encoding of `src/cell_bound.py` (used for $L(8,22)$ and $L(8,23)$ in the main README), with the lower half fixed to $A$ and at most 13 cross edges, solved by CaDiCaL 1.5.3 (`scripts/complete_sat.py`):

| half $A$ | k | complete_dfs5 | SAT encoding |
|---|---|---|---|
| `1be4e41be41b1be4e41b1be41be4e41b` | 10 | LIMIT | UNSAT, 39 s |
| `0778788778878778b44b4bb44bb4b44b` | 10 | LIMIT | UNSAT, 24 s |
| `1be4e41be41b1be4e41b1be41be4e41b` | 11 | LIMIT | UNSAT, 29 s |

On record halves from `solve/tests/records.txt` the same script returns SAT, with witnesses that `solve/check.c` accepts.

```
python3 scripts/complete_sat.py ../src/cell_bound.py 1be4e41be41b1be4e41b1be41be4e41b 10 105 13    # needs python-sat
```

## Completion by solve, k = 2

`solve`, in the build with a 64-bit counter in R7 (`scripts/make_solve_count.sh`), on the 41,513,448 seeds of the first pass (`scripts/sc_solve2.sh`, `scripts/sc_check2.sh`):

```
K=2: kept seeds 41513448 tasks 1000 instances 41513448 answers 41513448 UNSAT 41513448 SAT 0 LIMIT 0 cpu 429529.7 s max r7calls per task 1238024949 (solve, 64-bit stamp)
K=2: SECOND CHECK: NO HEAVY HALF COMPLETES TO A 105-EDGE SNAKEPIT
```


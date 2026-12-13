# Second check

Every step of the first pass is redone with the other program.

| step | first pass | second check |
|---|---|---|
| k = 2: listing the heavy halves | `q7seeds2` (Proposition 6, Corollary 7) | `gen`, compared class by class |
| k = 2: completion | `complete_dfs5` | `solve` (64-bit counter build) |
| k = 3..5: listing | `gen` | `q7seeds2` + `gen canon`, compared class by class |
| k = 3..23: completion | `solve` | `complete_dfs5` |

For $k\ge6$ the listing is not redone. A class in a $k\ge6$ window with $k(A)\le11$ also lies in the $k=5$ window ($v(A)\ge55$, $k(A)\le11$), where the two listers are compared. Classes with $k(A)\ge12$ have one lister, `gen`, validated as in the README.

## State

| k | listing compared | completion by the other program |
|---|---|---|
| 2 | agrees: 17,395,961 classes | running |
| 3, 4, 5 | running | running |
| 6..9, 12..14 | — | done: all UNSAT |
| 10, 11 | — | running; 3 instances hit the node limit, all UNSAT by a third program (below) |
| 15..23 | — | done: 2,953 instances, all UNSAT |

## Completion by complete_dfs5

| k | instances | UNSAT | SAT | LIMIT | CPU (s) | where |
|---|---|---|---|---|---|---|
| 6 | 175,228 | 175,228 | 0 | 0 | 356,270.1 | Fab |
| 7 | 122,499 | 122,499 | 0 | 0 | 249,996.5 | Fab |
| 8 | 92,616 | 92,616 | 0 | 0 | 40,866.8 | Fab |
| 9 | 43,821 | 43,821 | 0 | 0 | 34,874.0 | Fab |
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

## Node-limit instances

`complete_dfs5` stops an instance after $10^{10}$ search nodes and reports LIMIT. This happened for three instances, all halves with 63 or 64 vertices; `solve` had answered each UNSAT in under 3 s. They were decided by a third program, the SAT encoding of `src/cell_bound.py` (result 3 of the main README), with the lower half fixed to $A$ and at most 13 cross edges, solved by CaDiCaL 1.5.3 (`scripts/complete_sat.py`):

| half $A$ | k | complete_dfs5 | SAT encoding |
|---|---|---|---|
| `1be4e41be41b1be4e41b1be41be4e41b` | 10 | LIMIT | UNSAT, 39 s |
| `0778788778878778b44b4bb44bb4b44b` | 10 | LIMIT | UNSAT, 24 s |
| `1be4e41be41b1be4e41b1be41be4e41b` | 11 | LIMIT | UNSAT, 29 s |

On record halves from `solve/tests/records.txt` the same script returns SAT, with witnesses that `solve/check.c` accepts.

```
python3 scripts/complete_sat.py ../src/cell_bound.py 1be4e41be41b1be4e41b1be41be4e41b 10 105 13    # needs python-sat
```


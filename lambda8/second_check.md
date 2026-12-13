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
| 6 | — | done: 175,228 instances, all UNSAT |
| 7..14 | — | running |
| 15..23 | — | done: 2,953 instances, all UNSAT |

## Completion by complete_dfs5

| k | instances | UNSAT | SAT | LIMIT | CPU (s) | where |
|---|---|---|---|---|---|---|
| 6 | 175,228 | 175,228 | 0 | 0 | 356,270.1 | Fab |
| 15 | 1,325 | 1,325 | 0 | 0 | 181.0 | laptop |
| 16 | 1,199 | 1,199 | 0 | 0 | 48.0 | laptop |
| 17 | 193 | 193 | 0 | 0 | 6.5 | laptop |
| 18 | 152 | 152 | 0 | 0 | 5.3 | laptop |
| 19 | 53 | 53 | 0 | 0 | 0.9 | laptop |
| 20 | 16 | 16 | 0 | 0 | 0.1 | laptop |
| 21 | 10 | 10 | 0 | 0 | 0.0 | laptop |
| 22 | 3 | 3 | 0 | 0 | 0.0 | laptop |
| 23 | 2 | 2 | 0 | 0 | 0.0 | laptop |

The instance lists are the first pass's. Fab is LSE's Slurm cluster; the laptop is an Apple M2, one core. Output of `scripts/sc_check.sh`: `out/sc_k6.txt`, `out/sc_k15_23.txt`.

## Listing compared, k = 2

`scripts/cmp_task.sh` canonicalises the first pass's seeds and `scripts/cmp_check.sh` compares them with `gen`'s classes in the $k=2$ window:

```
K=2: window classes 17395961 (repeated 0), seed classes 17395961, not snakepit 0, outside window 0, missing 0, extra 0
K=2: GENERATION AGREES: the seeds are exactly the classes in the window
```

So the 41,513,448 seeds of the first pass are exactly the 17,395,961 classes of the window, some of them several times.


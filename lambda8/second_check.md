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
| 2 | running | running |
| 3, 4, 5 | running | running |
| 6..14 | — | running |
| 15..23 | — | done: 2,953 instances, all UNSAT |

## Completion by complete_dfs5, k = 15..23

| k | instances | UNSAT | SAT | LIMIT | CPU (s) |
|---|---|---|---|---|---|
| 15 | 1,325 | 1,325 | 0 | 0 | 181.0 |
| 16 | 1,199 | 1,199 | 0 | 0 | 48.0 |
| 17 | 193 | 193 | 0 | 0 | 6.5 |
| 18 | 152 | 152 | 0 | 0 | 5.3 |
| 19 | 53 | 53 | 0 | 0 | 0.9 |
| 20 | 16 | 16 | 0 | 0 | 0.1 |
| 21 | 10 | 10 | 0 | 0 | 0.0 |
| 22 | 3 | 3 | 0 | 0 | 0.0 |
| 23 | 2 | 2 | 0 | 0 | 0.0 |

Laptop (Apple M2), one core; the instance lists are the first pass's. Output of `scripts/sc_check.sh`: `out/sc_k15_23.txt`.

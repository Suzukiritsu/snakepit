# First pass

The criterion is Corollary 9 of `reduction.pdf`, with the windows in `windows_table.md`. Each instance asks whether one heavy half $A$ (one representative per $\mathrm{Aut}(Q_7)$-class) completes to a snakepit in $Q_8$ with $k$ components, 105 edges and at most 13 cross edges.

## k = 3..23: gen + solve

The classes are listed by `gen` and decided by `solve`. Each window's count is checked against `gen`'s own per-$(v,k)$ class counts (`scripts/fp_split.sh`).

| k | instances | UNSAT | SAT | LIMIT | CPU (s) | where |
|---|---|---|---|---|---|---|
| 3 | 19,043,774 | 19,043,774 | 0 | 0 | 799,421.9 | Fab |
| 4 | 3,947,172 | 3,947,172 | 0 | 0 | 338,483.6 | Fab |
| 5 | 3,058,524 | 3,058,524 | 0 | 0 | 420,668.2 | Fab |
| 6 | 175,228 | 175,228 | 0 | 0 | 25,410.1 | Fab |
| 7 | 122,499 | 122,499 | 0 | 0 | 13,647.8 | Fab |
| 8 | 92,616 | 92,616 | 0 | 0 | 3,944.8 | Fab |
| 9 | 43,821 | 43,821 | 0 | 0 | 1,640.9 | Fab |
| 10 | 144,182 | 144,182 | 0 | 0 | 5,065.2 | Fab |
| 11 | 44,165 | 44,165 | 0 | 0 | 2,582.5 | Fab |
| 12 | 81,793 | 81,793 | 0 | 0 | 4,470.5 | Fab |
| 13 | 12,524 | 12,524 | 0 | 0 | 1,271.9 | Fab |
| 14 | 13,813 | 13,813 | 0 | 0 | 754.1 | Fab |
| 15 | 1,325 | 1,325 | 0 | 0 | 66.9 | laptop |
| 16 | 1,199 | 1,199 | 0 | 0 | 16.2 | laptop |
| 17 | 193 | 193 | 0 | 0 | 1.7 | laptop |
| 18 | 152 | 152 | 0 | 0 | 0.4 | laptop |
| 19 | 53 | 53 | 0 | 0 | 0.1 | laptop |
| 20 | 16 | 16 | 0 | 0 | 0.1 | laptop |
| 21 | 10 | 10 | 0 | 0 | 0.0 | laptop |
| 22 | 3 | 3 | 0 | 0 | 0.0 | laptop |
| 23 | 2 | 2 | 0 | 0 | 0.0 | laptop |

Fab is LSE's Slurm cluster; the laptop is an Apple M2, one core. CPU is the sum of `solve`'s own per-instance times. In all, the first pass used about 900 core-hours on Fab, listing, splitting and the $k=2$ seed generation included.

## k = 2: q7seeds2 + complete_dfs5

The heavy halves are listed by `q7seeds2` from the 205,497 classes of heavy $Q_6$ layers that Corollary 7 allows for $k=2$ ($v(L)\ge27$, $k(L)\le11$), filtered to the window, and decided by `complete_dfs5`. By Corollary 7 every heavy half of the window is equivalent to at least one seed. The seeds fall into 17,395,961 classes, exactly `gen`'s classes in the window (`second_check.md`).

| k | layers | seeds | UNSAT | SAT | LIMIT | CPU (h) | where |
|---|---|---|---|---|---|---|---|
| 2 | 205,497 | 41,513,448 | 41,513,448 | 0 | 0 | 383 | Fab |

Output of `scripts/check.sh 2 1000`:

```
K=2 tasks missing 0 / 1000; layers used 205497 of 205497; seeds 41513448; SAT 0; LIMIT 0; output lines 0; completion CPU 383 h
K=2: NO COMPLETION FOR ANY SEED
```

## Overflow check for solve

`solve`'s rule R7 numbers its calls with a 32-bit signed counter (`stampv`). The answers are exact as long as no single process makes $2^{31}$ or more R7 calls. A build with a 64-bit counter (`scripts/make_solve_count.sh`) gives the same answers and prints the exact number of calls.
- k = 15..23: each whole list was run as one process, giving at most 61,910,555 calls ($k=15$). Each first-pass process for these $k$ handled at most that list.
- k = 3..14: `scripts/sc_r7.sh` reran the chunk with the largest CPU time of each $k$ with the 64-bit build, on Fab. Every answer equals the first pass's. The counts are in `out/r7.txt`; the largest is 464,810,489 ($k=5$).
- The highest rate in `out/r7.txt` is about 481,200 calls per CPU-second ($k=8$), and the longest first-pass chunk took 1,125.5 s ($k=3$). So no first-pass process can have made more than $2\times1{,}125.5\times481{,}200\approx1.08\times10^9<2^{31}$ calls, even if node speeds differ by a factor of 2.

## Conclusion

Every instance is UNSAT, so by Corollary 9, $L(8,k)\le104$ for $2\le k\le23$. With $L(8,1)=98$ and the paper's forest bound $L(8,k)+k\le128$ for $k\ge24$, $\Lambda(8)=104$. The second check (`second_check.md`) gives the same result.

For $k=22$ and $23$ this agrees with the split-and-SAT proof in the main README (result 3), which uses different programs throughout.

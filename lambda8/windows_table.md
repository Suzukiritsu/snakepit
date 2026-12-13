# Per-k windows used by the first pass of L(8,k) <= 104

For each k, the computation lists every Aut(Q7)-class of snakepits A in Q7 with
v(A) >= VAMIN and KMIN <= k(A) <= KAMAX, excluding k(A) > KTIE when v(A) = VTIE, and for each class asks the
completion question (A, K = k, E0 = 105, Cmax = 13): is there B in the other half with F = A + B a snakepit of Q8
with exactly k components, exactly 105 edges and at most 13 cross edges? The first pass checks that every answer is UNSAT.

The computation uses KMIN = 4: classes with k(A) <= 3 are not listed (L(7,k) + k <= 53 for k <= 3, Orland et al. App. D).

| k | v(F) = 105+k | VAMIN | KMIN | KAMAX | VTIE | KTIE | Cmax |
|---|---|---|---|---|---|---|---|
| 2 | 107 | 54 | 4 | 8 | - | - | 13 |
| 3 | 108 | 54 | 4 | 9 | 54 | 8 | 13 |
| 4 | 109 | 55 | 4 | 10 | - | - | 13 |
| 5 | 110 | 55 | 4 | 11 | 55 | 9 | 13 |
| 6 | 111 | 56 | 4 | 12 | - | - | 13 |
| 7 | 112 | 56 | 4 | 13 | 56 | 10 | 13 |
| 8 | 113 | 57 | 4 | 14 | - | - | 13 |
| 9 | 114 | 57 | 4 | 15 | 57 | 11 | 13 |
| 10 | 115 | 58 | 4 | 16 | - | - | 13 |
| 11 | 116 | 58 | 4 | 17 | 58 | 12 | 13 |
| 12 | 117 | 59 | 4 | 18 | - | - | 13 |
| 13 | 118 | 59 | 4 | 19 | 59 | 13 | 13 |
| 14 | 119 | 60 | 4 | 20 | - | - | 13 |
| 15 | 120 | 60 | 4 | 21 | 60 | 14 | 13 |
| 16 | 121 | 61 | 4 | 22 | - | - | 13 |
| 17 | 122 | 61 | 4 | 23 | 61 | 15 | 13 |
| 18 | 123 | 62 | 4 | 24 | - | - | 13 |
| 19 | 124 | 62 | 4 | 25 | 62 | 16 | 13 |
| 20 | 125 | 63 | 4 | 26 | - | - | 13 |
| 21 | 126 | 63 | 4 | 27 | 63 | 17 | 13 |
| 22 | 127 | 64 | 4 | 28 | - | - | 13 |
| 23 | 128 | 64 | 4 | 29 | 64 | 18 | 13 |

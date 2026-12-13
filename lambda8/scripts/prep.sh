#!/bin/bash
# Build the programs and the Q6 layer list (all Q6 pits with v >= 27, k <= 14, up to Aut(Q6)); about 3 minutes.
set -e
cd "$(dirname "$0")"
gcc -O3 -march=native -o q6layers q6layers.c
gcc -O3 -march=native -o q7seeds2 q7seeds2.c
gcc -O3 -march=native -o complete_dfs5 complete_dfs5.c
./q6layers 27 14 layers.txt
wc -l layers.txt

#!/bin/bash
# Writes the second check's job files, one command per line, each line run by fp_run.sh JOBFILE INDEX.
#   sc_plan.sh
# sc_a.txt  k = 6..14: first-pass chunks (50 per k) completed by dfs5, chunk split NP(K) ways
# sc_bK.txt k = 3, 4, 5: first-pass chunks (1000 / 500 / 500) completed by dfs5
# sc_c.txt  k = 3..5: listing by q7seeds2 and gen canon, 1000 tasks
# sc_d.txt  k = 2: the first pass's kept seeds completed by solve_count, 1000 tasks
# sc_r7.txt k = 3..14: the first pass's heaviest chunk of each k rerun by solve_count (exact R7 counts), 12 tasks
set -e
np() { case $1 in 6) echo 4;; 7) echo 2;; *) echo 1;; esac; }
: > sc_a.txt
for K in 6 7 8 9 10 11 12 13 14; do
  NP=$(np $K)
  for ((I = 0; I < 50; I++)); do
    if [ $NP -eq 1 ]; then echo "./sc_dfs5.sh $K $I" >> sc_a.txt
    else for ((P = 0; P < NP; P++)); do echo "./sc_dfs5.sh $K $I $P $NP" >> sc_a.txt; done; fi
  done
done
for K in 3 4 5; do
  NCH=500; [ $K -eq 3 ] && NCH=1000
  : > sc_b$K.txt
  for ((I = 0; I < NCH; I++)); do echo "./sc_dfs5.sh $K $I" >> sc_b$K.txt; done
done
: > sc_c.txt
for I in $(seq 0 999); do echo "SEEDDIR=\${TMPDIR:-.} ./sc_list.sh 1000 $I 3 4 5" >> sc_c.txt; done
: > sc_d.txt
for I in $(seq 0 999); do echo "./sc_solve2.sh $I" >> sc_d.txt; done
for K in 3 4 5 6 7 8 9 10 11 12 13 14; do echo "./sc_r7.sh $K"; done > sc_r7.txt
wc -l sc_r7.txt sc_a.txt sc_b3.txt sc_b4.txt sc_b5.txt sc_c.txt sc_d.txt

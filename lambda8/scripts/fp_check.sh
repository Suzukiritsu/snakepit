#!/bin/bash
# First pass, verdict for K: every chunk done, every instance answered UNSAT, total = gen's window count.
#   fp_check.sh K NCHUNK
K=$1; NCH=$2; R=fps_k$K; bad=0
for ((I = 0; I < NCH; I++)); do [ -e $R/done_$I ] || { echo "chunk $I not done"; bad=1; }; done
[ $bad -eq 0 ] || { echo "K=$K: INCOMPLETE"; exit 1; }
cat $R/sum_*.txt | awk -v K=$K -v want="$(awk '{print $2}' $R/count.txt)" '
  { n += $2; l += $4; u += $6; s += $8; m += $10; t += $12 }
  END { printf "K=%d: window %d instances %d answers %d UNSAT %d SAT %d LIMIT %d cpu %.1f s\n", K, want, n, l, u, s, m, t
        if (n == want && l == n && u == n && s == 0 && m == 0) printf "K=%d: FIRST PASS: NO HEAVY HALF COMPLETES TO A 105-EDGE SNAKEPIT\n", K
        else { printf "K=%d: NOT CLEAN\n", K; exit 1 } }'

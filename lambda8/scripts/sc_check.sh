#!/bin/bash
# Second check, verdict for K >= 3: every chunk done, every instance answered UNSAT by complete_dfs5, total = gen's
# window count (fps_kK/count.txt, written and checked by fp_split.sh).
#   sc_check.sh K NCHUNK [NP]      (NP: the split used with sc_dfs5.sh, default 1)
K=$1; NCH=$2; NP=${3:-1}; R=scd_k$K; bad=0
for ((I = 0; I < NCH; I++)); do
  if [ $NP -eq 1 ]; then [ -e $R/done_$I ] || { echo "chunk $I not done"; bad=1; }
  else for ((P = 0; P < NP; P++)); do [ -e $R/done_${I}_$P ] || { echo "chunk $I part $P not done"; bad=1; }; done; fi
done
[ $bad -eq 0 ] || { echo "K=$K: INCOMPLETE"; exit 1; }
cat $R/sum_*.txt | awk -v K=$K -v want="$(awk '{print $2}' fps_k$K/count.txt)" -v outl="$(cat $R/out_*.txt | wc -l)" '
  { n += $2; l += $4; u += $6; s += $8; m += $10; t += $12; c++ }
  END { printf "K=%d: window %d chunks %d instances %d answers %d UNSAT %d SAT %d LIMIT %d cpu %.1f s (dfs5)\n", K, want, c, n, l, u, s, m, t
        if (n == want && l == n && u == n && s == 0 && m == 0 && outl == 0) printf "K=%d: SECOND CHECK: NO HEAVY HALF COMPLETES TO A 105-EDGE SNAKEPIT\n", K
        else { printf "K=%d: NOT CLEAN\n", K; exit 1 } }'

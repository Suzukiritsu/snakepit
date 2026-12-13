#!/bin/bash
# Second check, verdict for k = 2: every task done, every kept seed answered UNSAT by solve_count, and the number of
# instances equal to the number of seeds the first pass kept (the "kept n" of the "seeds generated" line in res_k2/gen_TASK.txt).
#   sc_check2.sh NTASK
N=$1; R=sci_k2; bad=0
for ((I = 0; I < N; I++)); do [ -e $R/done_$I ] || { echo "task $I not done"; bad=1; }; done
[ $bad -eq 0 ] || { echo "K=2: INCOMPLETE"; exit 1; }
want=$(cat res_k2/gen_*.txt | awk '/seeds generated/ { for (i = 1; i < NF; i++) if ($i == "kept") s += $(i + 1) } END {print s + 0}')
cat $R/sum_*.txt | awk -v want="$want" '
  { n += $2; l += $4; u += $6; s += $8; m += $10; t += $12; if ($14 + 0 > r) r = $14 + 0; c++ }
  END { printf "K=2: kept seeds %d tasks %d instances %d answers %d UNSAT %d SAT %d LIMIT %d cpu %.1f s max r7calls per task %.0f (solve, 64-bit stamp)\n", want, c, n, l, u, s, m, t, r
        if (n == want && l == n && u == n && s == 0 && m == 0) printf "K=2: SECOND CHECK: NO HEAVY HALF COMPLETES TO A 105-EDGE SNAKEPIT\n"
        else { printf "K=2: NOT CLEAN\n"; exit 1 } }'

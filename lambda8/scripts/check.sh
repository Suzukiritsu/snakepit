#!/bin/bash
# Check a finished run: every task done, every layer used once, no seed SAT or cut off.
# Usage: check.sh K NTASK [TAG]   (TAG, e.g. m345: the run was task_multi.sh with K in 3 4 5, and the layers
#                                  are counted from res_TAG with that run's generation bounds)
cd "$(dirname "$0")"
K=$1; N=$2; TAG=$3; R=res_k$K
VAMIN=$(( (105 + K + 1) / 2 )); KAMAX=$(( K + 6 )); GD=$R
if [ -n "$TAG" ]; then
  GD=res_$TAG; VAMIN=999; KAMAX=0
  for k in $(echo ${TAG#m} | fold -w1); do
    va=$(( (105 + k + 1) / 2 )); [ $va -lt $VAMIN ] && VAMIN=$va; [ $((k + 6)) -gt $KAMAX ] && KAMAX=$((k + 6))
  done
fi
missing=0; for ((i = 0; i < N; i++)); do [ -f $R/done_$i ] || missing=$((missing + 1)); done
want=$(awk -v vm=$VAMIN -v km=$((KAMAX + 3)) '2 * $2 >= vm && $4 <= km' layers.txt | wc -l)
used=$(cat $GD/gen_*.txt | awk '/^done:/ {s += $4} END {print s + 0}')
seeds=$(cat $R/sum_*.txt | awk '/^seeds/ {s += $2} END {print s + 0}')
sat=$(cat $R/sum_*.txt | awk '/^seeds/ {s += $4} END {print s + 0}')
lim=$(cat $R/sum_*.txt | awk '/^seeds/ {s += $6} END {print s + 0}')
outl=$(cat $R/out_*.txt | wc -l)
cpu=$(cat $R/sum_*.txt | awk '/^seeds/ {s += substr($8, 1, length($8) - 1)} END {printf "%.0f", s / 3600}')
echo "K=$K tasks missing $missing / $N; layers used $used of $want; seeds $seeds; SAT $sat; LIMIT $lim; output lines $outl; completion CPU ${cpu} h"
[ $missing -eq 0 ] && [ "$used" -eq "$want" ] && [ $sat -eq 0 ] && [ $lim -eq 0 ] && [ $outl -eq 0 ] && echo "K=$K: NO COMPLETION FOR ANY SEED"

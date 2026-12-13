#!/bin/bash
# Check a finished second-check run: every task done, every kept seed solved once, every answer UNSAT, and the number
# of instances equal to the number of seeds the main run completed (res_k$K/sum_*.txt).
# Usage: indep_check.sh K NTASK
cd "$(dirname "$0")"
K=$1; N=$2; R=ind_k$K
missing=0; for ((i = 0; i < N; i++)); do [ -f $R/done_$i ] || missing=$((missing + 1)); done
read inst lines uns sat lim cpu <<< $(cat $R/sum_*.txt | awk '{a += $2; b += $4; c += $6; d += $8; e += $10; f += $12} END {printf "%d %d %d %d %d %.0f", a, b, c, d, e, f / 3600}')
main=$(cat res_k$K/sum_*.txt | awk '/^seeds/ {s += $2} END {print s + 0}')
echo "K=$K indep: tasks missing $missing / $N; instances $inst (main run: $main); answers $lines; UNSAT $uns; SAT $sat; LIMIT $lim; CPU ${cpu} h"
[ $missing -eq 0 ] && [ "$inst" -eq "$main" ] && [ "$lines" -eq "$inst" ] && [ "$uns" -eq "$inst" ] && echo "K=$K: INDEPENDENT SOLVER: NO COMPLETION FOR ANY SEED"

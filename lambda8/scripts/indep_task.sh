#!/bin/bash
# Second check: the independent solver (solve, from experiments/indep/solve.c) on the seeds that task.sh or
# task_multi.sh kept in keep_k$K/s_$TASK.txt.gz.
# Usage: indep_task.sh K NTASK TASK      (E0 = 105, CMAX = 13; per-instance limit 3600 s, reported as LIMIT)
set -e -o pipefail
cd "$(dirname "$0")"
K=$1; N=$2; I=$3; R=ind_k$K; S=keep_k$K/s_$I.txt.gz
mkdir -p $R
[ -f $R/done_$I ] && exit 0
[ -f $S ] || { echo "missing $S" >&2; exit 1; }
gzip -dc $S | awk -v K=$K '{print $1, K, 105, 13}' | ./solve -t 3600 > $R/out_$I.txt
n=$(gzip -dc $S | wc -l | tr -d " ")
awk -v n="$n" '{c[$1]++; t += $NF} END {printf "instances %d lines %d UNSAT %d SAT %d LIMIT %d cpu %.1f\n", n, NR, c["UNSAT"], c["SAT"], c["LIMIT"], t}' $R/out_$I.txt > $R/sum_$I.txt
gzip -f $R/out_$I.txt
touch $R/done_$I

#!/bin/bash
# Second check, k = 2: the seeds the first pass kept (keep_k2/s_TASK.txt.gz, listed by q7seeds2 and completed there by
# complete_dfs5) completed by solve_count, the solve.c build with a 64-bit R7 stamp that prints its R7 call count.
#   sc_solve2.sh TASK      (E0 = 105, CMAX = 13; per-instance limit 3600 s, reported as LIMIT)
# Writes sci_k2/out_TASK.txt.gz, sci_k2/sum_TASK.txt ("instances n lines n UNSAT n SAT n LIMIT n cpu s r7calls n")
# and sci_k2/done_TASK.
set -e -o pipefail
cd "$(dirname "$0")"
I=$1; R=sci_k2; S=keep_k2/s_$I.txt.gz
mkdir -p $R
[ -f $R/done_$I ] && exit 0
[ -f res_k2/done_$I ] || { echo "first-pass task $I not done" >&2; exit 1; }
[ -f $S ] || { echo "missing $S" >&2; exit 1; }
gzip -dc $S | awk '{print $1, 2, 105, 13}' | ./solve_count -t 3600 > $R/out_$I.txt 2> $R/err_$I.txt
n=$(gzip -dc $S | wc -l | tr -d ' ')
r7=$(awk '$1 == "r7calls" {print $2}' $R/err_$I.txt)
[ -n "$r7" ] || { echo "no r7calls line" >&2; exit 1; }
awk -v n="$n" -v r7="$r7" '{c[$1]++; t += $NF} END {printf "instances %d lines %d UNSAT %d SAT %d LIMIT %d cpu %.1f r7calls %s\n", n, NR, c["UNSAT"], c["SAT"], c["LIMIT"], t, r7}' \
  $R/out_$I.txt > $R/sum_$I.txt
gzip -f $R/out_$I.txt
touch $R/done_$I

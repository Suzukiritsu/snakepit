#!/bin/bash
# First pass, stage 3: complete chunk I of K with the solver.
#   fp_solve.sh K I
# Writes fps_kK/out_I.txt.gz, fps_kK/sum_I.txt ("instances n lines n UNSAT n SAT n LIMIT n cpu s") and fps_kK/done_I.
set -e -o pipefail
K=$1; I=$2; R=fps_k$K
[ -e $R/done_$I ] && exit 0
gzip -dc $R/in_$I.txt.gz | ./solve -t ${TLIM:-3600} > $R/out_$I.txt
n=$(gzip -dc $R/in_$I.txt.gz | wc -l | tr -d ' ')
awk -v n="$n" '{c[$1]++; t += $NF} END {printf "instances %d lines %d UNSAT %d SAT %d LIMIT %d cpu %.1f\n", n, NR, c["UNSAT"], c["SAT"], c["LIMIT"], t}' $R/out_$I.txt > $R/sum_$I.txt
gzip -f $R/out_$I.txt
touch $R/done_$I

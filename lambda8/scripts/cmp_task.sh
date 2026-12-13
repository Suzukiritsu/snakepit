#!/bin/bash
# Canonical forms, by the independent program's canon, of the seeds kept by main-run task TASK for K.
#   cmp_task.sh K NTASK TASK
# Reads keep_kK/s_TASK.txt.gz; writes cmp_kK/c_TASK.txt.gz (lines "hex v k", sorted, unique) and cmp_kK/done_TASK.
set -e -o pipefail
K=$1; N=$2; I=$3; R=cmp_k$K
mkdir -p $R
[ -e $R/done_$I ] && exit 0
gzip -dc keep_k$K/s_$I.txt.gz | awk '{print $1}' | ./gen canon \
  | LC_ALL=C sort -u -S 200M -T $R | gzip -c > $R/c_$I.tmp.gz
mv $R/c_$I.tmp.gz $R/c_$I.txt.gz
touch $R/done_$I

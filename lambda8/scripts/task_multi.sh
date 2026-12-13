#!/bin/bash
# One array task for several K at once: the seeds of the layers with index = TASK mod NTASK are generated once,
# with the loosest bounds over the K given, then filtered and completed for each K.
# Usage: task_multi.sh NTASK TASK K1 [K2 ...]      (E0 = 105, CMAX = 13)
#   env SEEDDIR: where the seed files go (default: here; node-local disk is fine, a lost file is regenerated)
#   env KEEPSEEDS=1 (default): each K's filtered seeds are kept as keep_k$K/s_$TASK.txt.gz for the second check.
#   Per K: v(A) >= ceil((105 + K)/2), 4 <= k(A) <= K + 6; for odd K, v(A) = (105 + K)/2 also needs
#   k(A) <= floor((K + 13)/2).
set -e
cd "$(dirname "$0")"
N=$1; I=$2; shift 2; KS="$*"
TAG=m$(echo $KS | tr -d ' ')
GVA=999; GKA=0
for K in $KS; do
  VA=$(( (105 + K + 1) / 2 )); KA=$(( K + 6 ))
  [ $VA -lt $GVA ] && GVA=$VA; [ $KA -gt $GKA ] && GKA=$KA
done
G=res_$TAG; SD=${SEEDDIR:-.}/seeds_${TAG}; mkdir -p $G $SD
alldone=1; for K in $KS; do [ -f res_k$K/done_$I ] || alldone=0; done
[ $alldone -eq 1 ] && exit 0
if [ ! -f $G/gendone_$I ] || [ ! -f $SD/g_$I.txt ]; then
  ./q7seeds2 layers.txt $GVA 4 $GKA $SD/g_$I.txt $I $N 2> $G/gen_$I.txt
  touch $G/gendone_$I
fi
for K in $KS; do
  R=res_k$K; mkdir -p $R
  [ -f $R/done_$I ] && continue
  VA=$(( (105 + K + 1) / 2 )); KA=$(( K + 6 ))
  VTIE=-1; [ $(( (105 + K) % 2 )) -eq 0 ] && VTIE=$(( (105 + K) / 2 ))
  awk -v va=$VA -v ka=$KA -v vt=$VTIE -v km=$(( (K + 13) / 2 )) \
      '$2 >= va && $4 >= 4 && $4 <= ka && !($2 == vt && $4 > km)' $SD/g_$I.txt > $SD/s${K}_$I.txt
  echo "gen $G/gen_$I.txt bounds $GVA 4 $GKA; seeds generated $(wc -l < $SD/g_$I.txt) kept $(wc -l < $SD/s${K}_$I.txt)" > $R/gen_$I.txt
  NDEC=8 QUIET=1 ./complete_dfs5 $SD/s${K}_$I.txt $K 105 13 > $R/out_$I.txt 2> $R/sum_$I.txt
  if [ "${KEEPSEEDS:-1}" = 1 ]; then
    mkdir -p keep_k$K; gzip -c $SD/s${K}_$I.txt > keep_k$K/s_$I.tmp.gz && mv keep_k$K/s_$I.tmp.gz keep_k$K/s_$I.txt.gz
  fi
  touch $R/done_$I
  rm -f $SD/s${K}_$I.txt
done
rm -f $SD/g_$I.txt

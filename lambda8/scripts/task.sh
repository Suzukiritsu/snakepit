#!/bin/bash
# One array task: seeds of the layers with index = TASK mod NTASK, then their completions.
# Usage: task.sh K NTASK TASK      (E0 = 105, CMAX = 13; seed bounds from the reduction lemma)
#   v(A) >= ceil((105 + K)/2), 4 <= k(A) <= K + 6; for odd K, a seed with v(A) = (105 + K)/2 (equal halves)
#   also has k(A) <= floor((K + 13)/2), the half with fewer components being taken.
# env KEEPSEEDS=1 (default): the task's seeds are kept as keep_k$K/s_$TASK.txt.gz for the second check; 0: deleted.
# env GENONLY=1: only write keep_k$K/s_$TASK.txt.gz (and keep_k$K/gen_$TASK.txt); no completion, res_k$K untouched.
set -e
cd "$(dirname "$0")"
K=$1; N=$2; I=$3
VAMIN=$(( (105 + K + 1) / 2 )); KAMAX=$(( K + 6 ))
VTIE=-1; [ $(( (105 + K) % 2 )) -eq 0 ] && VTIE=$(( (105 + K) / 2 ))
KTIE=$(( (K + 13) / 2 ))
R=res_k$K; KD=keep_k$K; mkdir -p $R seeds_k$K $KD
if [ "${GENONLY:-0}" = 1 ]; then
  [ -f $KD/s_$I.txt.gz ] && exit 0
  ./q7seeds2 layers.txt $VAMIN 4 $KAMAX seeds_k$K/g_$I.txt $I $N 2> $KD/gen_$I.txt
  awk -v vt=$VTIE -v km=$KTIE '!($2 == vt && $4 > km)' seeds_k$K/g_$I.txt | gzip -c > $KD/s_$I.tmp.gz
  mv $KD/s_$I.tmp.gz $KD/s_$I.txt.gz
  rm -f seeds_k$K/g_$I.txt
  exit 0
fi
[ -f $R/done_$I ] && exit 0
./q7seeds2 layers.txt $VAMIN 4 $KAMAX seeds_k$K/g_$I.txt $I $N 2> $R/gen_$I.txt
awk -v vt=$VTIE -v km=$KTIE '!($2 == vt && $4 > km)' seeds_k$K/g_$I.txt > seeds_k$K/s_$I.txt
echo "seeds generated $(wc -l < seeds_k$K/g_$I.txt) kept $(wc -l < seeds_k$K/s_$I.txt)" >> $R/gen_$I.txt
NDEC=8 QUIET=1 ./complete_dfs5 seeds_k$K/s_$I.txt $K 105 13 > $R/out_$I.txt 2> $R/sum_$I.txt
if [ "${KEEPSEEDS:-1}" = 1 ]; then gzip -c seeds_k$K/s_$I.txt > $KD/s_$I.tmp.gz && mv $KD/s_$I.tmp.gz $KD/s_$I.txt.gz; fi
touch $R/done_$I
rm -f seeds_k$K/s_$I.txt seeds_k$K/g_$I.txt

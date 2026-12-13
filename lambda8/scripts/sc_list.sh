#!/bin/bash
# Second check, k = 3..5 listing by the other program: the seeds of the layers with index = TASK mod NTASK (q7seeds2,
# Proposition 6 / Corollary 7), generated once with the loosest bounds over the K given, filtered per K (window of
# Proposition 3 with the tie rule), then reduced to classes by gen's canonical form. No completion.
#   sc_list.sh NTASK TASK K1 [K2 ...]
# env SEEDDIR: scratch directory for the generated seeds (default: here; node-local disk is fine).
# Per K writes sclist_kK/s_TASK.txt.gz (seeds, "hex v e k"), sclist_kK/c_TASK.txt.gz (classes, "hex v k", sorted,
# unique), sclist_kK/gen_TASK.txt (counts) and sclist_kK/done_TASK.
set -e -o pipefail
cd "$(dirname "$0")"
N=$1; I=$2; shift 2; KS="$*"
TAG=$(echo $KS | tr -d ' ')
GVA=999; GKA=0
for K in $KS; do
  VA=$(( (105 + K + 1) / 2 )); KA=$(( K + 6 ))
  if [ $VA -lt $GVA ]; then GVA=$VA; fi
  if [ $KA -gt $GKA ]; then GKA=$KA; fi
done
alldone=1; for K in $KS; do [ -f sclist_k$K/done_$I ] || alldone=0; done
[ $alldone -eq 1 ] && exit 0
G=sclog_$TAG; SD=${SEEDDIR:-.}/scseeds_${TAG}_$I; mkdir -p $G $SD
./q7seeds2 layers.txt $GVA 4 $GKA $SD/g.txt $I $N 2> $G/gen_$I.txt
for K in $KS; do
  R=sclist_k$K; mkdir -p $R
  [ -f $R/done_$I ] && continue
  VA=$(( (105 + K + 1) / 2 )); KA=$(( K + 6 ))
  VTIE=-1; [ $(( (105 + K) % 2 )) -eq 0 ] && VTIE=$(( (105 + K) / 2 ))
  awk -v va=$VA -v ka=$KA -v vt=$VTIE -v km=$(( (K + 13) / 2 )) \
      '$2 >= va && $4 >= 4 && $4 <= ka && !($2 == vt && $4 > km)' $SD/g.txt > $SD/s$K.txt
  gzip -c $SD/s$K.txt > $R/s_$I.tmp.gz
  awk '{print $1}' $SD/s$K.txt | ./gen canon | LC_ALL=C sort -u -S 200M -T $SD | gzip -c > $R/c_$I.tmp.gz
  echo "generated $(wc -l < $SD/g.txt) kept $(wc -l < $SD/s$K.txt) classes $(gzip -dc $R/c_$I.tmp.gz | wc -l)" > $R/gen_$I.txt
  mv $R/s_$I.tmp.gz $R/s_$I.txt.gz
  mv $R/c_$I.tmp.gz $R/c_$I.txt.gz
  touch $R/done_$I
  rm -f $SD/s$K.txt
done
rm -f $SD/g.txt
rmdir $SD

#!/bin/bash
# Compares, for K, the classes the independent program lists in K's window with the classes of K's checked seeds.
#   cmp_check.sh K NTASK GNTASK      (NTASK main-run tasks, GNTASK gen pieces)
# Gen pieces: GENDIR/done_I and GENDIR/<GENPAT with I>, lines "hex v k ..." (default GENDIR=genc, GENPAT=x_%d.txt.gz;
# for the first pass's gen output use GENDIR=fpg_T54 GENPAT=c_%d.txt.gz).
# Window: v >= VAMIN, 4 <= k <= K+6, and k <= (K+13)/2 when v = (105+K)/2 (tie rule).
# Writes cmpw_kK/missing.txt (window classes with no seed) and cmpw_kK/extra.txt (seed classes not in the window list).
set -e -o pipefail
K=$1; N=$2; GN=$3; W=cmpw_k$K; GENDIR=${GENDIR:-genc}; GENPAT=${GENPAT:-x_%d.txt.gz}
VAMIN=${VAMIN:-$(( (105 + K + 1) / 2 ))}; KAMAX=$(( K + 6 ))
VTIE=-1; [ $(( (105 + K) % 2 )) -eq 0 ] && VTIE=$(( (105 + K) / 2 )); KTIE=$(( (K + 13) / 2 ))
miss=0
for ((I = 0; I < GN; I++)); do [ -e $GENDIR/done_$I ] || { echo "gen piece $I not done"; miss=1; }; done
for ((I = 0; I < N; I++)); do [ -e cmp_k$K/done_$I ] || { echo "cmp task $I not done"; miss=1; }; done
[ $miss -eq 0 ] || { echo "K=$K: INCOMPLETE"; exit 1; }
mkdir -p $W
WIN='$2 >= va && $3 >= 4 && $3 <= ka && !($2 == vt && $3 > km)'
for ((I = 0; I < GN; I++)); do gzip -dc $GENDIR/$(printf "$GENPAT" $I) | awk '{print $1, $2, $3}'; done \
  | awk -v va=$VAMIN -v ka=$KAMAX -v vt=$VTIE -v km=$KTIE "$WIN" | LC_ALL=C sort -S 1G -T $W > $W/gen.txt
for ((I = 0; I < N; I++)); do gzip -dc cmp_k$K/c_$I.txt.gz; done | LC_ALL=C sort -u -S 1G -T $W > $W/seeds.txt
g=$(wc -l < $W/gen.txt | tr -d ' ')
gd=$(uniq -d $W/gen.txt | wc -l | tr -d ' ')
s=$(wc -l < $W/seeds.txt | tr -d ' ')
bad=$(grep -c notsnakepit $W/seeds.txt || true)
out=$(awk -v va=$VAMIN -v ka=$KAMAX -v vt=$VTIE -v km=$KTIE "!($WIN)" $W/seeds.txt | wc -l | tr -d ' ')
LC_ALL=C comm -23 $W/gen.txt $W/seeds.txt > $W/missing.txt
LC_ALL=C comm -13 $W/gen.txt $W/seeds.txt > $W/extra.txt
m=$(wc -l < $W/missing.txt | tr -d ' '); x=$(wc -l < $W/extra.txt | tr -d ' ')
echo "K=$K: window classes $g (repeated $gd), seed classes $s, not snakepit $bad, outside window $out, missing $m, extra $x"
if [ "$gd$bad$out$m$x" = "00000" ]; then
  echo "K=$K: GENERATION AGREES: the seeds are exactly the classes in the window"
else
  echo "K=$K: GENERATION DIFFERS"
fi

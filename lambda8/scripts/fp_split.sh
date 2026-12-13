#!/bin/bash
# First pass, stage 2: K's window from the classes of fpg_TAG, dealt round-robin into NCHUNK instance files.
#   fp_split.sh K TAG NTASK NCHUNK
# Window (Proposition 3): v >= ceil((105+K)/2), 4 <= k <= K+6, and k <= floor((K+13)/2) when v = (105+K)/2.
# Writes fps_kK/in_I.txt.gz (lines "hex K 105 13", I = 0..NCHUNK-1) and fps_kK/count.txt.
set -e -o pipefail
K=$1; TAG=$2; N=$3; NCH=$4; D=fpg_$TAG; R=fps_k$K
VAMIN=$(( (105 + K + 1) / 2 )); KAMAX=$(( K + 6 ))
VTIE=-1; [ $(( (105 + K) % 2 )) -eq 0 ] && VTIE=$(( (105 + K) / 2 )); KTIE=$(( (K + 13) / 2 ))
for ((J = 0; J < N; J++)); do [ -e $D/done_$J ] || { echo "gen piece $J not done"; exit 1; }; done
mkdir -p $R
WIN='$2 >= va && $3 >= 4 && $3 <= ka && !($2 == vt && $3 > km)'
# expected count, from gen's own per-(v,k) counts
want=$(cat $D/e_*.txt | awk -v va=$VAMIN -v ka=$KAMAX -v vt=$VTIE -v km=$KTIE \
  '$1 == "#" && $2 == "v" { v = $3; k = $5; if (v >= va && k >= 4 && k <= ka && !(v == vt && k > km)) s += $7 } END { print s + 0 }')
for ((J = 0; J < N; J++)); do gzip -dc $D/c_$J.txt.gz; done \
  | awk -v va=$VAMIN -v ka=$KAMAX -v vt=$VTIE -v km=$KTIE -v K=$K -v NCH=$NCH "$WIN"' { print (n++ % NCH), $1, K, 105, 13 }' \
  | LC_ALL=C sort -s -n -k1,1 -S 1G -T $R \
  | awk -v R=$R 'BEGIN { cur = "none" } { id = $1 ""; if (id != cur) { if (cur != "none") close(cmd); cur = id; cmd = "gzip -c > " R "/in_" cur ".txt.gz" } print $2, $3, $4, $5 | cmd } END { if (cur != "none") close(cmd) }'
got=0; for ((I = 0; I < NCH; I++)); do [ -e $R/in_$I.txt.gz ] || gzip -c < /dev/null > $R/in_$I.txt.gz; got=$(( got + $(gzip -dc $R/in_$I.txt.gz | wc -l) )); done
echo "window $want instances $got" > $R/count.txt
[ "$want" = "$got" ] || { echo "K=$K: COUNT MISMATCH: gen counts $want, instances written $got"; exit 1; }
echo "K=$K: $got instances in $NCH chunks"

#!/bin/bash
# Second check, k >= 3: chunk I of K's first-pass instances (fps_kK/in_I.txt.gz, lines "hex K 105 13", the heavy halves
# listed by gen) completed by complete_dfs5, the program the first pass did not use for these K.
#   sc_dfs5.sh K I [P NP]      (optional: only the lines with (line number - 1) mod NP = P, for long chunks)
# env NODELIM: per-instance node cap, reported as LIMIT (default 1e10, roughly 40 min on one core).
# Writes scd_kK/out_J.txt (SAT and LIMIT lines only), scd_kK/sum_J.txt ("instances n lines n UNSAT n SAT n LIMIT n cpu s")
# and scd_kK/done_J, where J = I, or I_P when NP is given.
set -e -o pipefail
cd "$(dirname "$0")"
K=$1; I=$2; P=${3:-0}; NP=${4:-1}; S=fps_k$K/in_$I.txt.gz; R=scd_k$K
J=$I; [ $NP -gt 1 ] && J=${I}_$P
mkdir -p $R
[ -e $R/done_$J ] && exit 0
[ -f $S ] || { echo "missing $S" >&2; exit 1; }
# dfs5 reads "hex v e k"; it uses only hex (|B| = E0 + K - |A| comes from the mask), v is printed, e and k are unused.
gzip -dc $S | awk -v K=$K -v P=$P -v NP=$NP '
  BEGIN { for (i = 0; i < 16; i++) { c = 0; x = i; while (x) { c += x % 2; x = int(x / 2) }
          pc[sprintf("%x", i)] = c; pc[sprintf("%X", i)] = c } }
  { if (NF != 4 || $2 != K || $3 != 105 || $4 != 13 || length($1) != 32) { print "bad line " NR > "/dev/stderr"; exit 2 }
    if ((NR - 1) % NP != P) next
    v = 0; for (j = 1; j <= 32; j++) v += pc[substr($1, j, 1)]; print $1, v, 0, 0 }' > $R/in_$J.tmp
NDEC=8 QUIET=1 NODELIM=${NODELIM:-10000000000} ./complete_dfs5 $R/in_$J.tmp $K 105 13 > $R/out_$J.txt 2> $R/err_$J.txt
n=$(wc -l < $R/in_$J.tmp | tr -d ' ')
awk -v n="$n" '$1 == "seeds" { printf "instances %d lines %d UNSAT %d SAT %d LIMIT %d cpu %.1f\n", n, $2, $2 - $4 - $6, $4, $6, $8 + 0 }' \
  $R/err_$J.txt > $R/sum_$J.tmp
[ -s $R/sum_$J.tmp ] || { echo "no summary line" >&2; exit 1; }
mv $R/sum_$J.tmp $R/sum_$J.txt
rm -f $R/in_$J.tmp
touch $R/done_$J

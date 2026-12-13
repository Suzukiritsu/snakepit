#!/bin/bash
# Exact R7 count for the first pass of K: reruns K's heaviest chunk (largest cpu in fps_kK/sum_I.txt) with solve_count,
# the solve.c build with a 64-bit R7 stamp that prints its number of R7 calls, and checks that every answer equals
# the first pass's.
#   sc_r7.sh K
# Writes r7/kK.txt ("K k chunk I cpu_first c cpu_rerun c r7calls n answers same|DIFFERENT") and r7/done_K.
set -e -o pipefail
cd "$(dirname "$0")"
K=$1; R=fps_k$K; mkdir -p r7
[ -e r7/done_$K ] && exit 0
best=$(for f in $R/sum_*.txt; do i=${f##*sum_}; echo "${i%.txt} $(awk '{print $12}' $f)"; done | sort -k2,2 -g | tail -1)
I=${best% *}; C=${best#* }
gzip -dc $R/in_$I.txt.gz | ./solve_count -t 3600 > r7/out_k$K.txt 2> r7/err_k$K.txt
n=$(awk '$1 == "r7calls" {print $2}' r7/err_k$K.txt)
[ -n "$n" ] || { echo "no r7calls line" >&2; exit 1; }
c2=$(awk '{t += $NF} END {printf "%.1f", t}' r7/out_k$K.txt)
same=DIFFERENT
cmp -s <(cut -d' ' -f1 r7/out_k$K.txt) <(gzip -dc $R/out_$I.txt.gz | cut -d' ' -f1) && same=same
echo "K $K chunk $I cpu_first $C cpu_rerun $c2 r7calls $n answers $same" > r7/k$K.txt
touch r7/done_$K

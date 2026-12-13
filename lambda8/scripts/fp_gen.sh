#!/bin/bash
# First pass, stage 1: the Aut(Q7)-classes of snakepits with v >= VMIN and KMIN <= k <= KMAX, piece TASK of NTASK.
#   fp_gen.sh TAG VMIN KMIN KMAX NTASK TASK
# Needs ./gen and parents_TAG.txt, written once by: ./gen enum7 VMIN KMIN KMAX -W parents_TAG.txt
# Writes fpg_TAG/c_TASK.txt.gz (lines "hex v k"), fpg_TAG/e_TASK.txt (classes per (v,k)), fpg_TAG/done_TASK.
set -e -o pipefail
TAG=$1; VMIN=$2; KMIN=$3; KMAX=$4; N=$5; I=$6; D=fpg_$TAG
mkdir -p $D
[ -e $D/done_$I ] && exit 0
./gen enum7 $VMIN $KMIN $KMAX -L parents_$TAG.txt -p $I -q $N 2> $D/e_$I.txt | gzip -c > $D/c_$I.tmp.gz
grep -q "^# total" $D/e_$I.txt
mv $D/c_$I.tmp.gz $D/c_$I.txt.gz
touch $D/done_$I

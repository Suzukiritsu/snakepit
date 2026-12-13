#!/bin/bash
# Build the job lists for fp_run.sh.
#   fp_plan.sh gen TAG VMIN KMIN KMAX NPIECE      writes parents_TAG.txt, appends NPIECE lines to gen_jobs.txt
#   fp_plan.sh split K TAG NPIECE NCHUNK          runs fp_split.sh (needs every gen piece of TAG), appends NCHUNK lines to solve_jobs.txt
set -e -o pipefail
case "$1" in
  gen)   TAG=$2; [ -s parents_$TAG.txt ] || ./gen enum7 $3 $4 $5 -W parents_$TAG.txt 2> parents_$TAG.err
         for ((J = 0; J < $6; J++)); do echo "./fp_gen.sh $TAG $3 $4 $5 $6 $J"; done >> gen_jobs.txt ;;
  split) ./fp_split.sh $2 $3 $4 $5
         for ((I = 0; I < $5; I++)); do echo "./fp_solve.sh $2 $I"; done >> solve_jobs.txt ;;
  *) echo "usage: fp_plan.sh gen|split ..."; exit 1 ;;
esac

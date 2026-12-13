#!/bin/bash
# Run line INDEX (0-based) of JOBFILE: for Slurm arrays, INDEX = OFFSET + $SLURM_ARRAY_TASK_ID.
#   fp_run.sh JOBFILE INDEX
set -e -o pipefail
cmd=$(sed -n "$(( $2 + 1 ))p" "$1")
[ -n "$cmd" ] || exit 0
eval "$cmd"

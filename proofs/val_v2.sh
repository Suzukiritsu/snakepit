#!/bin/bash
#SBATCH -p medium -c 1 --mem-per-cpu 3G --time=0-02:00:00 -J v2val -o logs/v2val_%a.out --array=0-102
# model v2 validation: rows n=5,6 (SAT at the exact value, UNSAT one above) and Q7 k=1..16 (SAT at the exact value)
cd ~/snakepit
read n k E exp < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" tests_v2.txt)
r=$(timeout 3600 venv/bin/python src/cell_bound2.py --n $n --k $k --E $E | grep '^v2')
echo "expect $exp | ${r:-TIMEOUT n=$n k=$k E=$E}"

#!/bin/bash
#SBATCH -p medium -c 1 --mem-per-cpu 3G --time=1-00:00:00 -J conq7 -o logs/conq7_%a.out --array=0-31
# Q7 control (k=4, >= 53 edges, proved infeasible by the paper): 32 parts of the 1024 open cubes
cd ~/snakepit
venv/bin/python src/conquer.py cubes/n7_k4.jsonl --part $SLURM_ARRAY_TASK_ID --parts 32 --limit 1800 --out results/n7_k4_p${SLURM_ARRAY_TASK_ID}.jsonl

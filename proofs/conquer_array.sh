#!/bin/bash
#SBATCH -p largespot,smallspot -c 1 --mem-per-cpu 3G --time=2-00:00:00 --requeue -J conq -o logs/conq_%a.out --array=0-735
# 23 instances x 32 parts; each part solves every 32nd open cube of its instance, 30 min limit per cube
P=32
cd ~/snakepit
i=$SLURM_ARRAY_TASK_ID; g=$((i / P)); part=$((i % P))
if [ $g -eq 22 ]; then N=7; K=4; else N=8; K=$((g + 2)); fi
venv/bin/python src/conquer.py cubes/n${N}_k${K}.jsonl --part $part --parts $P --limit 1800 --out results/n${N}_k${K}_p${part}.jsonl

#!/bin/bash
#SBATCH -p largespot -c 1 --mem-per-cpu 3G --time=1-00:00:00 --requeue -J cube -o logs/cube_%a.out --array=2-24
# tasks 2..23: Q8, exactly k components, >= 105 edges (depth 12); task 24: Q7 control k=4, >= 53 edges (depth 10)
cd ~/snakepit
if [ $SLURM_ARRAY_TASK_ID -eq 24 ]; then N=7; K=4; E=53; D=10; else N=8; K=$SLURM_ARRAY_TASK_ID; E=105; D=12; fi
venv/bin/python src/cube.py --n $N --k $K --E $E --depth $D --out cubes/n${N}_k${K}.jsonl
venv/bin/python src/cubecheck.py cubes/n${N}_k${K}.jsonl

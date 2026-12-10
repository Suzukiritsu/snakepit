#!/bin/bash
#SBATCH -p smallspot,largespot -c 1 --mem-per-cpu 6G --time=03:00:00 --requeue -J b4 -o logs/b4_%A_%a.out
# One line of the task file per array task: cubes id config solver units limit outfile [extra flags, e.g. --quarter]
cd ~/snakepit
read cubes id config solver units limit out flags < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" "$TASKS")
mkdir -p "$(dirname "$out")"
venv/bin/python src/bench4.py "$cubes" --id "$id" --config "$config" --solver "$solver" --units "$units" --limit "$limit" --out "$out" $flags

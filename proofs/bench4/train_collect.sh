#!/bin/bash
#SBATCH -p smallspot -c 1 --mem-per-cpu 6G --time=02:00:00 --requeue -J trainc -o logs/trainc_%j.out
# Build analysis/train/features.jsonl (incremental) and runs.jsonl + tree_leaves.jsonl (rebuilt); see analysis/train/README.md.
cd ~/snakepit
venv/bin/python analysis/train/features.py *.txt
venv/bin/python analysis/train/collect.py

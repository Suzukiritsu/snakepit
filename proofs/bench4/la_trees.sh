#!/bin/bash
#SBATCH -p smallspot -c 1 --mem-per-cpu 6G --time=00:40:00 --requeue -J latree -o logs/latree_%j.out
# Re-run the look-ahead splits made before the tree record existed, with --tree; the split is deterministic, so the
# pieces must come out identical to the ones already run (checked with cmp).
cd ~/snakepit
mkdir -p analysis/train/trees /tmp/qz_lt
run() {   # cubes id depth existing-pieces name
  venv/bin/python srcx/cube3_la.py "$1" --id "$2" --depth "$3" --out /tmp/qz_lt/$5.jsonl --tree analysis/train/trees/$5.tree.jsonl
  if cmp -s /tmp/qz_lt/$5.jsonl "$4"; then echo "$5 same"; else echo "$5 DIFFERENT"; fi
}
run cubes/v3x_n8_k21.jsonl n8k21.E105.c10.kA15.eA48 4 cubes/la/k21_c10.jsonl k21_c10
run cubes/v3x_n8_k3.jsonl n8k03.E105.c12.kA8.eA46 5 cubes/la/k03_c12.jsonl k03_c12
i=0
while read -r id; do i=$((i+1)); run cubes/la/k03_c12.jsonl "$id" 3 cubes/la/rs/l2_$i.jsonl l2_$i; done < rs_ids_1.txt

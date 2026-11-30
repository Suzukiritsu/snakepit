#!/bin/bash
# Lambda(8) <= 104 iff no snakepit in Q8 with k components and >= 105 edges, k = 2..23 (one SAT instance each).
cd ~/snakepit
for k in $(seq 2 23); do
  sbatch -p small -c 1 --mem 7G --time=7-00:00:00 -J q8k$k -o logs/q8_k${k}_%j.out --wrap "/usr/bin/time -v venv/bin/python src/cell_bound.py --n 8 --k $k --E 105"
done
sbatch -p small -c 1 --mem 7G --time=7-00:00:00 -J q7k4 -o logs/q7_k4_%j.out --wrap "/usr/bin/time -v venv/bin/python src/cell_bound.py --n 7 --k 4 --E 53"

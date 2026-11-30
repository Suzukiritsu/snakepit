#!/bin/bash
cd ~/snakepit; date
for v in v2 v3; do printf '%s validation: ' $v; cat logs/${v}val_*.out 2>/dev/null | awk '{e=$2; r=($0~/TIMEOUT/)?"TIMEOUT":($0~/UNSAT in/)?"UNSAT":"SAT"; s=(r==e)?"OK":(r=="TIMEOUT"?"TO":"FAIL"); c[s]++} END{for(s in c) printf "%s=%d ", s, c[s]; print ""}'; cat logs/${v}val_*.out 2>/dev/null | awk '{e=$2; r=($0~/TIMEOUT/)?"TIMEOUT":($0~/UNSAT in/)?"UNSAT":"SAT"; if(r!=e) print "   NOT OK:", $0}' | head -5; done
grep -h 'UNSAT in\|Elapsed' logs/q7v2_*.out logs/q7v3_*.out logs/q7_k4_*.out 2>/dev/null
venv/bin/python src/fabstat.py | grep -v 'solved    0'
squeue --me -h -o '%j %t' | sort | uniq -c | sort -rn | head -8

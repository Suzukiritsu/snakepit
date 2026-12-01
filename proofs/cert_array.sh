#!/bin/bash
#SBATCH -p smallspot,largespot -c 1 --mem-per-cpu 6G --time=10:00:00 --requeue -J cert -o logs/cert_%a.out --array=0-350%10
# LRAT certificate for one k = 22/23 sub-case per task (line i of cubes/v3_n8_k2223.jsonl):
# CNF without lex constraints (src/dump_cnf.py) -> CaDiCaL 3.1.0 with an LRAT proof -> lrat-check (drat-trim repo,
# commit 2e3b2dc) -> record the result, delete the proof (it is only needed for the check).
cd ~/snakepit
i=$SLURM_ARRAY_TASK_ID
out=certs/cert_$i.json
mkdir -p certs
if [ -s "$out" ] && grep -q '"verified": true' "$out"; then exit 0; fi
T=${TMPDIR:-/tmp}/cert_${SLURM_JOB_ID}_$i
mkdir -p "$T"
venv/bin/python src/dump_cnf.py cubes/v3_n8_k2223.jsonl --index "$i" --out "$T/s.cnf" > "$T/dump.json"
sha=$(sha256sum "$T/s.cnf" | cut -c1-64)
t0=$(date +%s)
tools/cadical/build/cadical -q --lrat=true --binary=false "$T/s.cnf" "$T/s.lrat" > "$T/solve.txt" 2>&1
rc=$?
t1=$(date +%s)
bytes=$(stat -c %s "$T/s.lrat")
tools/drat-trim/lrat-check "$T/s.cnf" "$T/s.lrat" > "$T/check.txt" 2>&1
t2=$(date +%s)
verified=false; grep -q '^c VERIFIED' "$T/check.txt" && verified=true
id=$(venv/bin/python -c "import json,sys; print(json.load(open(sys.argv[1]))['id'])" "$T/dump.json")
echo "{\"index\": $i, \"id\": \"$id\", \"cnf_sha256\": \"$sha\", \"solver\": \"CaDiCaL 3.1.0\", \"solve_exit\": $rc, \"solve_s\": $((t1 - t0)), \"proof_bytes\": $bytes, \"check_s\": $((t2 - t1)), \"verified\": $verified, \"node\": \"$(hostname)\"}" > "$out"
cat "$out" "$T/check.txt"
rm -rf "$T"

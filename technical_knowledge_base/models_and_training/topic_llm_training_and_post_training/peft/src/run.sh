#!/bin/sh
# run.sh: lesson 9's GPU queue under the shared bench lock, waiting up to an hour for it (the world's gpu.sh waits
# only 10 minutes). Usage: sh run.sh <queue file> [python script, default lora_runs.py queue]   (run it detached)
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l9 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l9; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8
if [ -n "$2" ]; then nice -n 15 "$2" -u "$1"; else nice -n 15 $P -u lora_runs.py queue "$1"; fi; rc=$?
kill $toucher; sh "$L" release bench l9; exit $rc

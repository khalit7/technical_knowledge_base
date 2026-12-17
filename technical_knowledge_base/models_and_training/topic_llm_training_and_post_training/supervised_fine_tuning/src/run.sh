#!/bin/sh
# run.sh: lesson 8's GPU queue (sft_runs.py all, then tokens.py) under the shared bench lock, waiting up to an hour for it
# (the world's gpu.sh waits only 10 minutes). Usage: sh run.sh <log file>   (run it detached; it touches the lock every 5 min)
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l8 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l8; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8
nice -n 15 $P -u sft_runs.py all && nice -n 15 $P -u tokens.py; rc=$?
kill $toucher; sh "$L" release bench l8; exit $rc

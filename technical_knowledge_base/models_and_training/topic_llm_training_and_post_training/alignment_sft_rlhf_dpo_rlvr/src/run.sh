#!/bin/sh
# run.sh: lesson 10's GPU queue (dpo_runs.py all) under the shared bench lock, waiting up to an hour for it
# (the world's gpu.sh waits only 10 minutes). Usage: sh run.sh <log file>   (run it detached; it touches the lock every 5 min)
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l10 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l10; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8
nice -n 15 $P -u ${SCRIPT:-dpo_runs.py} ${CMD:-all}; rc=$?
kill $toucher; sh "$L" release bench l10; exit $rc

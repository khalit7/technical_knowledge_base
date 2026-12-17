#!/bin/sh
# run.sh: lesson 13's GPU parts (measure.py <part> ...) under the shared bench lock, waiting up to an hour for it
# (the world's gpu.sh waits only 10 minutes), touching the lock every 5 minutes, releasing it at the end.
# Usage: sh run.sh <part> [<part> ...]   (run it detached; the log goes to stdout)
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l13 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l13; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8
nice -n 15 $P -u measure.py "$@" 2>&1 | grep -v -i "warning"; rc=$?
kill $toucher; sh "$L" release bench l13; exit $rc

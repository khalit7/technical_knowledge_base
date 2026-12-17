#!/bin/sh
# run.sh: lesson 11's GPU queue under the shared bench lock, waiting up to an hour for it (the world's gpu.sh waits
# only 10 minutes). Usage: sh run.sh <stage> where stage is 1, 2 or 3 (rl_runs.py all <stage>) or guest (guest_grpo.py).
# Run it detached; it touches the lock every 5 minutes and releases it at the end.
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l11 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l11; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8
if [ "$1" = guest ]; then shift; nice -n 15 $P -u guest_grpo.py "$@"; rc=$?
elif [ "$1" = cmd ]; then shift; nice -n 15 $P -u rl_runs.py "$@"; rc=$?
else nice -n 15 $P -u rl_runs.py all "$1"; rc=$?; fi
kill $toucher; sh "$L" release bench l11; exit $rc

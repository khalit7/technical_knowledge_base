#!/bin/sh
# run.sh: lesson 12's GPU queue under the shared bench lock (waits up to an hour for it). Usage:
#   sh run.sh all <stage>        (rh_runs.py all <stage>)
#   sh run.sh <rh_runs.py args>  (any single command, e.g. sh run.sh grpo strict --reward strict)
# Run it detached; it touches the lock every 5 minutes and releases it at the end.
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l12 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l12; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8
nice -n 15 $P -u rh_runs.py "$@"; rc=$?
kill $toucher; sh "$L" release bench l12; exit $rc

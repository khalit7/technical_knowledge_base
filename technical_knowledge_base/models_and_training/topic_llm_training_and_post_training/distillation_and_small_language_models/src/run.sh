#!/bin/sh
# run.sh: lesson 14's GPU queues under the shared bench lock (both GPUs), waiting up to an hour for it (the world's
# gpu.sh waits only 10 minutes). Usage: sh run.sh <queue for GPU 0> [queue for GPU 1]   (run it detached; it
# touches the lock every 5 minutes and releases it when both queues end)
cd "$(dirname "$0")" || exit 1
L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
P=${P:-$HOME/kb_data/llm_training/venv/bin/python}
sh "$L" acquire bench l14 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l14; done ) >/dev/null 2>&1 </dev/null & toucher=$!
export OMP_NUM_THREADS=8 PYTHONDONTWRITEBYTECODE=1
CUDA_VISIBLE_DEVICES=0 nice -n 15 $P -u distil_runs.py queue "$1" & g0=$!
if [ -n "$2" ]; then CUDA_VISIBLE_DEVICES=1 nice -n 15 $P -u distil_runs.py queue "$2" & g1=$!; wait $g1; fi
wait $g0; rc=$?
kill $toucher; sh "$L" release bench l14; exit $rc

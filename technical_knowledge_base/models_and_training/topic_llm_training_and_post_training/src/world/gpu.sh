#!/bin/sh
# gpu.sh: run one GPU command under the shared bench lock (.claude/skills/explainer-page/evidence/resource-safety.md),
# touching the lock every 5 minutes, releasing it when the command ends. Usage: sh gpu.sh <owner> <command...>
# Needs KB_SCRATCH (the shared scratch folder holding the locks); GPU from CUDA_VISIBLE_DEVICES (default 0).
L="$(dirname "$0")/../../../../../.claude/skills/explainer-page/scripts/lock.sh"
owner=$1; shift
sh "$L" acquire bench "$owner" 600 || exit 1
( while sleep 300; do sh "$L" touch bench "$owner"; done ) >/dev/null 2>&1 </dev/null & toucher=$!
CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8 nice -n 15 "$@"; rc=$?
kill $toucher; sh "$L" release bench "$owner"; exit $rc

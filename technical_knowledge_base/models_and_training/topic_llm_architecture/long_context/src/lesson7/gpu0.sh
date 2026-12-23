#!/bin/sh
# gpu0.sh: run one command on card 0 under the shared "bench" lock (owner arch-l7), touching the lock every 5 minutes and
# releasing it when the command ends; at most 4 CPU threads, nice 15. Usage: sh gpu0.sh <command...>  (KB_SCRATCH must be set)
L="$(dirname "$0")/../../../../../../.claude/skills/explainer-page/scripts/lock.sh"
sh "$L" acquire bench arch-l7 3600 || exit 1
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | head -1
( while sleep 300; do sh "$L" touch bench arch-l7; done ) >/dev/null 2>&1 </dev/null & toucher=$!
CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 nice -n 15 "$@"; rc=$?
kill $toucher; sh "$L" release bench arch-l7; exit $rc

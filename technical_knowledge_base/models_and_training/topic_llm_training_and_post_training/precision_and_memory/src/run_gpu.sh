#!/bin/sh
# run_gpu.sh: run measure.py parts under the shared bench lock (one acquisition, waiting up to an hour),
# touching the lock every 5 minutes and releasing it at the end. Usage: sh run_gpu.sh <python> <part> [<part> ...]
L="$(dirname "$0")/../../../../../.claude/skills/explainer-page/scripts/lock.sh"
P=$1; shift
sh "$L" acquire bench l3 3600 || exit 1
( while sleep 300; do sh "$L" touch bench l3; done ) >/dev/null 2>&1 </dev/null & toucher=$!
for part in "$@"; do
  echo "== $part $(date +%T)"
  CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} OMP_NUM_THREADS=8 nice -n 15 "$P" "$(dirname "$0")/measure.py" $part 2>&1 | grep -v -i warning
done
kill $toucher; sh "$L" release bench l3

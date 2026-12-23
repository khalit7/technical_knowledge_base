#!/bin/sh
# gpu0.sh: run one command on graphics card 0 under the shared "bench" lock (never takes it over; waits its turn), at low priority with
# 4 CPU threads, and release the lock when it ends. Usage: sh gpu0.sh <owner> <command...>. Needs KB_SCRATCH (the folder with the locks).
# Lesson 6 holds card 0 for at most about 10 minutes at a time (one command per hold); card 1 belongs to lessons 3, 4 and 5.
L="$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh"
owner=$1; shift
[ -e "$KB_SCRATCH/QUIET" ] && { echo "QUIET: nothing may run now"; exit 1; }
n=0
while :; do                                   # a card still busy after the lock is ours: give the lock back, wait, try again (at most 6 times)
  sh "$L" acquire bench "$owner" 3600 || exit 1
  used=$(nvidia-smi -i 0 --query-compute-apps=pid --format=csv,noheader | wc -l)
  [ "$used" -eq 0 ] && break
  echo "card 0 is in use"; sh "$L" release bench "$owner"; n=$((n+1)); [ $n -ge 6 ] && exit 1; sleep 30
done
echo "card 1 at start: $(nvidia-smi -i 1 --query-gpu=utilization.gpu --format=csv,noheader)"
CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=4 RAYON_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 nice -n 15 "$@"; rc=$?
sh "$L" release bench "$owner"; exit $rc

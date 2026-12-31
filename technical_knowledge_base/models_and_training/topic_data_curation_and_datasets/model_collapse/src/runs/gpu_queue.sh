#!/bin/bash
# dc-l15 GPU holds (GPU WAIT TIERS, lead 2026-12-28 20:45: lesson 15 waits 90 s): a hold starts only after the gpu1 lock has been seen
# free for 90 s in a row (lower lesson numbers wait less and go first).
# Card 1 only; refuses while QUIET exists or any compute process is on card 1. Lock touched every 5 min; released after
# each hold. Each hold runs gen.py (the jobs not done yet) for at most 23 minutes; sampling pauses in 1M-token parts.
# Stops if two holds in a row make no progress, or before a hold when under 55 GB of disk is free (lead, 2026-12-31: floor 50 GB).  usage: gpu_queue.sh
export KB_SCRATCH=~/kb_data/inference/scratch
HERE=$(cd "$(dirname "$0")" && pwd)
L=$(git -C "$HERE" rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l15/logs
export DC_WORLD=~/kb_data/data/l15/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
progress() { ls $DC_WORLD/runs/*/measure.json $DC_WORLD/tok/*.idx $DC_WORLD/tok/*.parts/*.npy 2>/dev/null | wc -l; }
left() { $PY -B -c "import gen; print(sum(not gen.done(j) for j in gen.J))"; }
take_lock() {
  while true; do
    free=0
    while [ $free -lt 90 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l15 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l15; sleep 30; continue; fi
    return
  done; }
cd "$HERE"; stuck=0; h=0
while [ "$(left)" -gt 0 ]; do
  gb=$(df -BG --output=avail ~ | tail -1 | tr -dc 0-9); [ "$gb" -lt 55 ] && { echo "$(date +%T) disk ${gb} GB free, under 55: queue stopped"; exit 2; }
  before=$(progress); take_lock; h=$((h+1))
  ( while sleep 300; do sh $L touch gpu1 dc-l15; done ) & T=$!
  echo "$(date +%T) hold $h start, $(left) jobs left"
  timeout 1440 nice -n 15 $PY -B gen.py --budget 1380 >> $LOG/gen_hold$h.log 2>&1; rc=$?
  kill $T; sh $L release gpu1 dc-l15
  after=$(progress); echo "$(date +%T) hold $h end rc=$rc, $(left) jobs left"
  if [ "$after" -le "$before" ]; then stuck=$((stuck+1)); [ $stuck -ge 2 ] && { echo "$(date +%T) no progress twice, queue stopped"; exit 1; }; else stuck=0; fi
  sleep 60
done
echo "$(date +%T) queue finished"

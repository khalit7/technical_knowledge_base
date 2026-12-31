#!/bin/bash
# dc-l13 GPU holds, LOWEST priority after dc-world and lessons 3 to 12 (lessons 18 and 19 wait longer): a hold starts only
# after the gpu1 lock has been seen free for 70 s in a row (lead, GPU WAIT TIERS, 2026-12-28 20:45; was 540) (anyone else polling would have taken it first).
# Card 1 only; refuses while QUIET exists or any compute process is on card 1. Lock touched every 5 min; released after
# each hold. Each hold runs cpt.py on the arms not done yet, at most 23 minutes (cpt.py stops before an arm that would not
# fit); then the lock is released and the queue waits again. Stops if a hold makes no progress twice.
# usage: gpu_queue.sh ARM [ARM ...]
export KB_SCRATCH=~/kb_data/inference/scratch
HERE=$(cd "$(dirname "$0")" && pwd)
L=$(git -C "$HERE" rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l13/logs; RUNS=~/kb_data/data/l13/w/runs
export DC_WORLD=~/kb_data/data/l13/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
left() { n=0; for a in "$@"; do [ -f $RUNS/$a/result.json ] || n=$((n+1)); done; echo $n; }
take_lock() {
  while true; do
    free=0
    while [ $free -lt 70 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l13 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l13; sleep 30; continue; fi
    return
  done; }
cd "$HERE"; stuck=0; h=0
while [ "$(left "$@")" -gt 0 ]; do
  fr=$(df -BG --output=avail / | tail -1 | tr -dc 0-9); [ "$fr" -lt 110 ] && { echo "$(date +%T) disk ${fr} GB free, under 110: queue stopped"; exit 1; }
  before=$(left "$@"); take_lock; h=$((h+1))
  ( while sleep 300; do sh $L touch gpu1 dc-l13; done ) & T=$!
  echo "$(date +%T) hold $h start, $before arms left"
  timeout 1440 nice -n 15 $PY -B cpt.py --budget 1380 "$@" >> $LOG/cpt_hold$h.log 2>&1; rc=$?
  kill $T; sh $L release gpu1 dc-l13
  after=$(left "$@"); echo "$(date +%T) hold $h end rc=$rc, $after arms left"
  if [ "$after" -ge "$before" ]; then stuck=$((stuck+1)); [ $stuck -ge 2 ] && { echo "$(date +%T) no progress twice, queue stopped"; exit 1; }; else stuck=0; fi
  sleep 60
done
echo "$(date +%T) queue finished"

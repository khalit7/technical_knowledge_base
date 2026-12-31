#!/bin/bash
# dc-l11 GPU jobs, one per gpu1 hold, LOWEST priority (after dc-world and lessons 3 to 10):
# a job starts only after the lock has been seen free for 50 s in a row (anyone polling for it would have taken it).
# Card 1 only; refuses while QUIET exists or any compute process is on card 1. Lock touched every 5 min; released after each job.
# usage: gpu_queue.sh eval_s0 l11_e16_s0 fw106_s0 ...   (a job "eval_s0" runs eval_ckpt.py; fw106/fw132: fresh FineWeb rows for
# 105,819,056 / 132,460,768 tokens (D' of the 16- and 8-time arms); others: <recipe>_s<seed> for 160M tokens)
export KB_SCRATCH=~/kb_data/inference/scratch
L=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l11/logs
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
for job in "$@"; do
  if [ "$job" = eval_s0 ]; then [ -f ~/kb_data/data/l11/work/fineweb_s0_heldout.json ] && continue
  else [ -f ~/kb_data/data/l11/w/runs/$job/result.json ] && { echo "$job done already"; continue; }; fi
  while true; do
    free=0
    while [ $free -lt 50 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l11 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l11; sleep 30; continue; fi
    break
  done
  ( while sleep 300; do sh $L touch gpu1 dc-l11; done ) & T=$!
  echo "$(date +%T) start $job"
  cd ~/kb_data/data/l11/scripts
  if [ "$job" = eval_s0 ]; then
    DC_WORLD=~/kb_data/data/l11/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 \
      timeout 600 nice -n 15 $PY -B eval_ckpt.py > $LOG/eval_s0.log 2>&1
  else
    rec=${job%_s*}; seed=${job##*_s}; tok=160e6
    case "$rec" in fw106) rec=fineweb; tok=105819056;; fw132) rec=fineweb; tok=132460768;; esac
    DC_WORLD=~/kb_data/data/l11/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 \
      timeout 1440 nice -n 15 $PY -B train_l11.py --name $job --recipe $rec --seed $seed --tokens $tok --evals 8 > $LOG/run_$job.log 2>&1
  fi
  rc=$?; kill $T; sh $L release gpu1 dc-l11
  echo "$(date +%T) end $job rc=$rc"
  sleep 60
done
echo "$(date +%T) queue finished"

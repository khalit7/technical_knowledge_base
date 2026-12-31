#!/bin/bash
# dc-l19 GPU jobs, one per gpu1 hold, LOWEST priority of all dc- queues (after dc-l18):
# a job starts only after the lock has been seen free for 120 s in a row (GPU WAIT TIERS: l19 waits 120 s).
# Card 1 only; refuses while QUIET exists or any compute process is on card 1. Lock touched every 5 min; released after each job.
# usage: gpu_queue.sh sorted global buf1k   (each a run l19_<order>_s0 of 160M tokens; "sorted_s1" for seed 1)
export KB_SCRATCH=~/kb_data/inference/scratch
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l19/logs
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
for job in "$@"; do
  case "$job" in *_s*) ord=${job%_s*}; seed=${job##*_s};; *) ord=$job; seed=0;; esac
  name=l19_${ord}_s${seed}
  [ -f ~/kb_data/data/l19/w/runs/$name/result.json ] && { echo "$name done already"; continue; }
  while true; do
    free=0
    while [ $free -lt 120 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l19 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l19; sleep 30; continue; fi
    break
  done
  ( while sleep 300; do sh $L touch gpu1 dc-l19; done ) & T=$!
  echo "$(date +%T) start $name"
  cd ~/kb_data/data/l19/scripts
  DC_WORLD=~/kb_data/data/l19/w ORDER=$ord PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 \
    timeout 1440 nice -n 15 $PY -B train_l19.py --name $name --recipe fineweb --seed $seed --tokens 160e6 --evals 10 > $LOG/run_$name.log 2>&1
  rc=$?; kill $T; sh $L release gpu1 dc-l19
  echo "$(date +%T) end $name rc=$rc"
  sleep 60
done
echo "$(date +%T) queue finished"

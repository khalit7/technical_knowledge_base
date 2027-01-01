#!/bin/bash
# dc-l18 GPU jobs, one per gpu1 hold, LOWEST priority of all dc- queues: a job starts only after the lock has been seen
# free for 110 s in a row (lead tiers, 20:45) (every other queue polls with a shorter window). Card 1 only; refuses while QUIET exists or any
# compute process is on card 1. Lock touched every 5 min; released after each job; 60 s pause between jobs.
# usage: gpu_queue.sh bench l18_docmask_s0 l18_docmask_s1 l18_pad_s0 l18_pad_s1 l18_bestfit_s0 l18_bestfit_s1
#   after bench the queue runs the trainer-copy check and stops if concat differs from fineweb_s0 by more than 0.01 in any logged loss
#   bench: four short timing runs (300 steps each: concat, docmask, pad, bestfit), about 6 minutes in one hold
#   l18_<pack>_s<seed>: a full 160M-position run with 8 evaluations (about 11 minutes)
export KB_SCRATCH=~/kb_data/inference/scratch
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l18/logs
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
[ -n "$UUID1" ] || { echo "no GPU 1"; exit 1; }
for job in "$@"; do
  fr=$(df -BG --output=avail ~ | tail -1 | tr -dc 0-9); [ "$fr" -lt 55 ] && { echo "$(date +%T) disk ${fr}G free, under 55 GB: queue stops"; exit 3; }
  if [ "$job" = bench ]; then [ -f ~/kb_data/data/l18/w/runs/bench_bestfit/result.json ] && { echo "bench done already"; continue; }
  else [ -f ~/kb_data/data/l18/w/runs/$job/result.json ] && { echo "$job done already"; continue; }; fi
  while true; do
    free=0
    while [ $free -lt 110 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l18 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l18; sleep 30; continue; fi
    break
  done
  ( while sleep 300; do sh $L touch gpu1 dc-l18; done ) & T=$!
  echo "$(date +%T) start $job"
  cd ~/kb_data/data/l18/scripts
  ENV="DC_WORLD=$HOME/kb_data/data/l18/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4"
  if [ "$job" = bench ]; then
    rc=0
    for pk in concat docmask pad bestfit; do
      env $ENV timeout 300 nice -n 15 $PY -B train_l18.py --pack $pk --recipe fineweb --seed 0 --tokens 160e6 --stop-after 300 --name bench_$pk > $LOG/bench_$pk.log 2>&1 || rc=$?
    done
  else
    pk=${job#l18_}; pk=${pk%_s*}; seed=${job##*_s}
    env $ENV timeout 1440 nice -n 15 $PY -B train_l18.py --pack $pk --recipe fineweb --seed $seed --tokens 160e6 --evals 8 > $LOG/run_$job.log 2>&1
    rc=$?
  fi
  kill $T; sh $L release gpu1 dc-l18
  echo "$(date +%T) end $job rc=$rc"
  if [ "$job" = bench ]; then   # the trainer-copy check (CPU): concat bench against fineweb_s0's logged losses; docmask bench must have run
    P18=~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/storage_and_loading
    env DC_WORLD=$HOME/kb_data/data/l18/w OMP_NUM_THREADS=2 nice -n 15 $PY -B collect.py $P18 > $LOG/collect_after_bench.log 2>&1
    $PY -c "import json,sys; c=json.load(open('$P18/src/data/l18.json')).get('copy_check') or {}; print('copy_check', c); sys.exit(0 if c.get('docmask_bench_ran') and c.get('max_abs_diff') is not None and c['max_abs_diff'] <= 0.01 else 1)" || { echo "$(date +%T) copy check FAILED: queue stops"; exit 2; }
  fi
  sleep 60
done
echo "$(date +%T) queue finished"

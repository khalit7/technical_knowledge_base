#!/bin/bash
# Lesson 5's four sparrow runs (rules.txt): card 1 only, lock gpu1 (owner dc-l5), one run plus its memorization test per hold,
# released between runs. Lower priority than dc-world, dc-l3 and dc-l4: before each acquire, wait while any of their GPU
# queues is alive or waiting for gpu1. usage: gpu_queue.sh   (runs already done, memo.json present, are skipped)
export KB_SCRATCH=~/kb_data/inference/scratch
HERE=$(cd "$(dirname "$0")" && pwd); R=$(git -C "$HERE" rev-parse --show-toplevel); L=$R/.claude/skills/explainer-page/scripts/lock.sh
WSRC=$R/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world
export DC_WORLD=~/kb_data/data/l5/w; PY=~/kb_data/data/world/venv/bin/python
others() {   # 0 if a higher-priority agent is queued for gpu1 or holds it
  pgrep -f "l3/scripts/runs.sh|scripts/runs.sh l3_|gpu_queue.sh $HOME/kb_data/data/l4" >/dev/null && return 0
  pgrep -f "lock.sh acquire gpu1 dc-(world|l3|l4)" >/dev/null && return 0
  grep -qE "^dc-(world|l3|l4)" $KB_SCRATCH/locks/gpu1/owner 2>/dev/null && return 0
  return 1; }
for job in "l5_dedup 0" "l5_copies 0" "l5_dedup 1" "l5_copies 1"; do
  set -- $job; name=${1}_s$2
  [ -f $DC_WORLD/runs/$name/memo.json ] && continue
  while true; do
    while [ -e $KB_SCRATCH/QUIET ] || others; do sleep 120; done
    sh $L acquire gpu1 dc-l5 36000 || { echo "no lock"; exit 3; }
    others && { sh $L release gpu1 dc-l5; sleep 120; continue; }
    UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
    if nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | grep -q "$UUID1"; then
      echo "$(date +%T) card 1 busy, waiting"; sh $L release gpu1 dc-l5; sleep 120; continue; fi
    break
  done
  ( while sleep 300; do sh $L touch gpu1 dc-l5; done ) & T=$!
  start=$(date +%s); echo "$(date +%T) start $name"; mkdir -p $DC_WORLD/runs/$name
  (cd $WSRC && CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 $PY train.py --name $name --recipe $1 --seed $2 --tokens 160e6 --evals 8 --save) > $DC_WORLD/runs/$name.log 2>&1; rc=$?
  [ $rc = 0 ] && (cd $HERE && CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 $PY l5_memo_eval.py $name) >> $DC_WORLD/runs/$name.log 2>&1; rc2=$?
  kill $T; sh $L release gpu1 dc-l5
  echo "$(date +%T) end $name rc=$rc memo=$rc2 held=$(( $(date +%s)-start ))s"
  sleep 90
done
echo "$(date +%T) queue done"

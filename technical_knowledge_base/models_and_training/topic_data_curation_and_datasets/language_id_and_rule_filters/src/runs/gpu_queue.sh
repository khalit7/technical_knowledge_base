#!/bin/bash
# Lesson 4's sparrow runs, one per hold of lock gpu1 (owner dc-l4), card 1 only, released between runs (rules.txt).
# usage: gpu_queue.sh <jobs file>   each line: arguments of the world's train.py. Done runs (result.json present) are skipped.
export KB_SCRATCH=~/kb_data/inference/scratch
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); L=$R/.claude/skills/explainer-page/scripts/lock.sh
WSRC=$R/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world
export L4=~/kb_data/data/l4/w DC_WORLD=~/kb_data/data/l4/w
PY=~/kb_data/data/world/venv/bin/python
while read -r line; do
  [ -z "$line" ] && continue
  name=$(echo "$line" | sed -n 's/.*--name \([^ ]*\).*/\1/p')
  [ -f $L4/runs/$name/result.json ] && continue
  while [ -e $KB_SCRATCH/QUIET ]; do sleep 30; done
  sh $L acquire gpu1 dc-l4 36000 || { echo "no lock"; exit 3; }
  UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
  if nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | grep -q "$UUID1"; then
    echo "$(date +%T) card 1 busy, waiting"; sh $L release gpu1 dc-l4; sleep 120; continue; fi
  ( while sleep 300; do sh $L touch gpu1 dc-l4; done ) & T=$!
  start=$(date +%s); echo "$(date +%T) start $name"
  mkdir -p $L4/runs/$name
  (cd $WSRC && CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 $PY train.py $line) > $L4/runs/$name.log 2>&1; rc=$?
  kill $T; sh $L release gpu1 dc-l4
  echo "$(date +%T) end $name rc=$rc held=$(( $(date +%s)-start ))s"
  sleep 90    # a fair turn for dc-world, dc-l3 and the CUDA session before the next acquire
done < "$1"

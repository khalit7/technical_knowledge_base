#!/bin/bash
# dc-l6 sparrow runs, one per gpu1 hold, LOWER priority than dc-world, dc-l3, dc-l4, dc-l5:
# a run starts only after the lock has been seen free for 90 s in a row (anyone polling for it would have taken it).
# Card 1 only; refuses while QUIET exists or any compute process is on card 1. Lock touched every 5 min; released after each run.
export KB_SCRATCH=~/kb_data/inference/scratch
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
W=~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l6/out/gpu
mkdir -p $LOG
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
for job in "first_wet_nomh 0" "first_wet_agg 0" "first_wet_nomh 1" "first_wet_agg 1"; do
  set -- $job; rec=$1; seed=$2; name=${rec}_s$seed
  [ -f ~/kb_data/data/l6/w/runs/$name/result.json ] && { echo "$name done already"; continue; }
  while true; do
    free=0
    while [ $free -lt 90 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l6 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l6; sleep 30; continue; fi
    break
  done
  ( while sleep 300; do sh $L touch gpu1 dc-l6; done ) & T=$!
  echo "$(date +%T) start $name"
  cd $W && DC_WORLD=~/kb_data/data/l6/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 \
    timeout 1440 nice -n 15 $PY -B train.py --name $name --recipe $rec --seed $seed --tokens 160e6 --evals 8 > $LOG/$name.log 2>&1
  rc=$?; kill $T; sh $L release gpu1 dc-l6
  echo "$(date +%T) end $name rc=$rc"
  sleep 60
done
echo "$(date +%T) queue finished"

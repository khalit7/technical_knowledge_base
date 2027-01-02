#!/bin/bash
# one GPU hold (card 0, lock bench, owner it-l4): magpie tuned lenses, 3 seeds trained + 3 untrained. Run after acquiring the lock.
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=0 KB_SCRATCH=~/kb_data/inference/scratch
PY=~/kb_data/interp/world/venv/bin/python; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
cd "$(dirname "$0")"
for job in "0 7539" "1 7539" "2 7539" "0 0" "1 0" "2 0"; do
  [ -f ~/kb_data/QUIET_NEVER ] && exit 1
  [ -f $KB_SCRATCH/QUIET ] && { echo QUIET; exit 1; }
  bash $L touch bench it-l4
  timeout 600 nice -n 15 $PY train_tuned.py $job --device cuda --steps 1500 --bs 32 | grep -v Warning | awk 'NR%6==1 || /saved/'
done

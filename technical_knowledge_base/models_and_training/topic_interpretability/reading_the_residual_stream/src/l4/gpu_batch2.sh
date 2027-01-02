#!/bin/bash
# one GPU hold (card 0, lock bench, owner it-l4): logit and tuned lens on Pythia-160M, then the guest. Run after acquiring the lock.
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=0 KB_SCRATCH=~/kb_data/inference/scratch HF_HUB_OFFLINE=1
PY=~/kb_data/interp/world/venv/bin/python; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
cd "$(dirname "$0")"
for w in ${WHICH:-pythia guest}; do
  [ -f $KB_SCRATCH/QUIET ] && { echo QUIET; exit 1; }
  bash $L touch bench it-l4
  timeout 1100 nice -n 15 $PY lens_open.py $w --steps ${STEPS:-600} --bs 8 2>&1 | grep -v -i warn
done

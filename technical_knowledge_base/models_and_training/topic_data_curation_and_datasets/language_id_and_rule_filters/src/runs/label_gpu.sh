#!/bin/bash
# The labeller's one hold of lock gpu1 (owner dc-l4-lab), card 1 only: python label.py grade in the inference venv.
export KB_SCRATCH=~/kb_data/inference/scratch
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel); L=$R/.claude/skills/explainer-page/scripts/lock.sh
V=~/kb_data/inference/venv; CU=$V/lib/python3.12/site-packages/nvidia/cu13
export L4=~/kb_data/data/l4/w
while [ -e $KB_SCRATCH/QUIET ]; do sleep 30; done
sh $L acquire gpu1 dc-l4-lab 36000 || exit 3
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
if nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | grep -q "$UUID1"; then echo "card 1 busy"; sh $L release gpu1 dc-l4-lab; exit 4; fi
( while sleep 300; do sh $L touch gpu1 dc-l4-lab; done ) & T=$!
start=$(date +%s)
(cd "$(dirname "$0")" && CUDA_HOME=$CU PATH=$CU/bin:$PATH CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 $V/bin/python label.py grade); rc=$?
kill $T; sh $L release gpu1 dc-l4-lab
echo "rc=$rc held=$(( $(date +%s)-start ))s"; exit $rc

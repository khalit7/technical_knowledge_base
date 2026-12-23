#!/bin/sh
# run_qwen7.sh SIZE SPEC...: qwen7.py on GPU card 1 under the gpu1 lock (owner eval-l7), with the engine environment the
# inference course uses (CUDA_HOME with lib64, FlashInfer workspace, offline hub). Takes and releases the lock itself;
# refuses to start if nvidia-smi shows a process on card 1. Usage: sh run_qwen7.sh 7b base:dev ref:dev
V=$HOME/kb_data/inference/venv
LOCK="$(dirname "$0")/../../../../../../.claude/skills/explainer-page/scripts/lock.sh"
export KB_SCRATCH=$HOME/kb_data/inference/scratch
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 MAX_JOBS=4 \
  CUDA_HOME=$HOME/kb_data/inference/cuda_home/venv FLASHINFER_WORKSPACE_BASE=$HOME/kb_data/inference/flashinfer_ws/venv \
  HF_HUB_OFFLINE=1 PATH=$V/bin:$PATH
unset PYTHONPATH
sh "$LOCK" acquire gpu1 eval-l7 1800 || exit 1
if [ -n "$(nvidia-smi -i 1 --query-compute-apps=pid --format=csv,noheader)" ]; then
  echo "card 1 is busy"; sh "$LOCK" release gpu1 eval-l7; exit 1
fi
cd "$(dirname "$0")" && nice -n 15 timeout 1700 $V/bin/python qwen7.py "$@"; rc=$?
sh "$LOCK" release gpu1 eval-l7
exit $rc

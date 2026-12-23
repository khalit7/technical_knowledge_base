#!/bin/sh
# run_qwen.sh pad|judge: qwen_judge.py on GPU card 1 under the gpu1 lock (owner eval-l6), with the engine environment the
# inference course uses (its src/world/serve_lib.engine_env: CUDA_HOME with lib64, FlashInfer workspace, offline hub).
# The caller holds the lock; this script only runs the job. Usage: sh run_qwen.sh pad
V=$HOME/kb_data/inference/venv
export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 MAX_JOBS=4 \
  CUDA_HOME=$HOME/kb_data/inference/cuda_home/venv FLASHINFER_WORKSPACE_BASE=$HOME/kb_data/inference/flashinfer_ws/venv \
  HF_HUB_OFFLINE=1 PATH=$V/bin:$PATH
unset PYTHONPATH
cd "$(dirname "$0")" && exec nice -n 15 timeout 1500 $V/bin/python qwen_judge.py "$1"

#!/bin/bash
# [CARD=0|1] gpu.sh <minutes> <name> ...: one hold of a card (card 1 under lock gpu1, the default; card 0 under lock bench), wren answers the named jobs until the minutes are over
CARD=${CARD:-1}; K1=gpu1; [ "$CARD" = 0 ] && K1=bench
export KB_SCRATCH=~/kb_data/inference/scratch HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=$CARD VLLM_LOGGING_LEVEL=WARNING VLLM_NO_USAGE_STATS=1
export CUDA_HOME=~/kb_data/inference/cuda_home/venv_fast FLASHINFER_WORKSPACE_BASE=~/kb_data/inference/flashinfer_ws/venv_fast PATH=~/kb_data/inference/venv_fast/bin:$PATH   # the inference course: kernels rebuilt for this card
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; cd "$(dirname "$0")" || exit 1
sh $L acquire $K1 rag-l16 14400 || exit 1
u=9999; for t in 1 2 3 4 5 6 7 8; do u=$(nvidia-smi -i $CARD --query-gpu=memory.used --format=csv,noheader,nounits); [ "$u" -lt 500 ] && break; sleep 10; done
if [ "$u" -ge 500 ]; then echo "card $CARD not empty: $u MiB"; sh $L release $K1 rag-l16; exit 1; fi
( while sleep 240; do sh $L touch $K1 rag-l16; done ) & K=$!
date +%T; nice -n 15 ~/kb_data/inference/venv_fast/bin/python -B "${SCRIPT:-run.py}" "$@"; rc=$?
kill $K; sh $L release $K1 rag-l16; date +%T; exit $rc

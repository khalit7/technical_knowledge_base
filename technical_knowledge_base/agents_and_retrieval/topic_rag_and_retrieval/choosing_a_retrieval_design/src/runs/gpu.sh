#!/bin/bash
# one hold of card 1: gpu.sh final.py, gpu.sh final2.py
export KB_SCRATCH=~/kb_data/inference/scratch HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=1
R=~/tech_knowledge_base; L=$R/.claude/skills/explainer-page/scripts/lock.sh
sh $L acquire gpu1 rag-last 14400 || exit 1
u=$(nvidia-smi -i 1 --query-gpu=memory.used --format=csv,noheader,nounits)
if [ "$u" -ge 500 ]; then echo "card 1 not empty: $u MiB"; sh $L release gpu1 rag-last; exit 1; fi
( while sleep 300; do sh $L touch gpu1 rag-last; done ) & T=$!
timeout 1500 nice -n 15 ~/kb_data/rag/venv/bin/python -B "$(dirname "$0")/${1:-final.py}"; rc=$?
kill $T; sh $L release gpu1 rag-last; date +%T; exit $rc

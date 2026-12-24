#!/bin/bash
# gpu.sh "<python args>" ...: one hold of card 1 (lock gpu1, at most 25 minutes): starts wren's server (and the small model's), runs the scripts, stops the servers it started
export KB_SCRATCH=~/kb_data/inference/scratch HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 VLLM_LOGGING_LEVEL=WARNING VLLM_NO_USAGE_STATS=1
L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; B=~/kb_data/rag/l20; cd "$(dirname "$0")" || exit 1; V=~/kb_data/inference/venv_fast
sh $L acquire gpu1 rag-l20 28800 || exit 1
u=9999; for t in 1 2 3 4 5 6 7 8; do u=$(nvidia-smi -i 1 --query-gpu=memory.used --format=csv,noheader,nounits); [ "$u" -lt 500 ] && break; sleep 10; done
if [ "$u" -ge 500 ]; then echo "card 1 not empty: $u MiB"; sh $L release gpu1 rag-l20; exit 1; fi
( while sleep 240; do sh $L touch gpu1 rag-l20; done ) & K=$!; date +%T
hub=~/.cache/huggingface/hub; PIDS=()
serve() { # name port folder share context
  ( export CUDA_HOME=~/kb_data/inference/cuda_home/venv_fast FLASHINFER_WORKSPACE_BASE=~/kb_data/inference/flashinfer_ws/venv_fast PATH=$V/bin:$PATH
    exec setsid nice -n 10 $V/bin/python -m vllm.entrypoints.cli.main serve "$3" --served-model-name $1 --port $2 --host 127.0.0.1 --dtype bfloat16 --max-model-len $5 --gpu-memory-utilization $4 --enable-prefix-caching --enable-prompt-tokens-details --seed 0 --disable-uvicorn-access-log > $B/server-$1.log 2>&1 ) & PIDS+=($!)
  for i in $(seq 1 240); do curl -sf http://127.0.0.1:$2/health > /dev/null && { echo "$1 up after $i x 2 s"; return 0; }; kill -0 ${PIDS[-1]} 2>/dev/null || break; sleep 2; done
  echo "FAILED to start $1"; tail -20 $B/server-$1.log; return 1; }
rc=0
if serve wren 8720 $hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28 .66 8192 && { [ -z "$SMALL" ] || serve small 8721 $(ls -d $hub/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/* | head -1) .14 8192; }; then
  for c in "$@"; do echo "== $c $(date +%T)"; nice -n 10 ~/kb_data/rag/venv/bin/python -B $c 2>&1 | grep -v 'Loading weights'; [ ${PIPESTATUS[0]} = 0 ] || { rc=1; echo "FAILED $c"; }; done
else rc=1; fi
for p in "${PIDS[@]}"; do kill -TERM -- -$p 2>/dev/null || kill $p; done; for i in $(seq 1 30); do u=$(nvidia-smi -i 1 --query-gpu=memory.used --format=csv,noheader,nounits); [ "$u" -lt 500 ] && break; sleep 2; done
kill $K; sh $L release gpu1 rag-l20; date +%T; exit $rc

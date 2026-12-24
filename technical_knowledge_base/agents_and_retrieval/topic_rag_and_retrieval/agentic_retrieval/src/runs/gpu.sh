# [CARD=0] gpu.sh <7b|4b|none> "<command>": one hold of card 1 (lock gpu1), or of card 0 (lock bench). Starts the server of this lesson (vLLM, port 8014, model name "wren"), runs the command in this folder ($PY is Python), stops the server.
export KB_SCRATCH=~/kb_data/inference/scratch CUDA_VISIBLE_DEVICES=${CARD:-1} CUDA_DEVICE_ORDER=PCI_BUS_ID HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false
K=gpu1; [ "${CARD:-1}" = 0 ] && K=bench; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; cd "$(dirname "$0")"; B=~/kb_data/rag/l14; export PY="nice -n 15 $B/venv/bin/python -B"
sh $L acquire $K rag-l14 28800 || exit 9
S=; trap '[ -n "$S" ] && kill -TERM -- -$S 2>/dev/null; sleep 6; [ -n "$S" ] && kill -KILL -- -$S 2>/dev/null; sh $L release $K rag-l14' EXIT
for i in $(seq 60); do u=$(nvidia-smi -i ${CARD:-1} --query-gpu=memory.used --format=csv,noheader,nounits); [ "$u" -lt 1500 ] && break; sleep 5; done
[ "$u" -lt 1500 ] || { echo "card not empty: $u"; exit 8; }
date; H=~/.cache/huggingface/hub
if [ "$1" != none ]; then
  if [ "$1" = 7b ]; then M=$H/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28; T=hermes; else M=$H/models--Qwen--Qwen3.5-4B/snapshots/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a; T=${PARSER:-qwen3_coder}; EXTRA="--language-model-only $EXTRA"; fi   # the 4B has a part for images; its start-up test fails on this driver, and we send no images
  PATH=$HOME/kb_data/inference/venv/bin:$PATH setsid nice -n 15 ~/kb_data/inference/venv/bin/vllm serve $M --served-model-name wren --port 8014 --host 127.0.0.1 --dtype bfloat16 --gpu-memory-utilization ${MEM:-.8} --max-model-len 24576 --seed 0 --enable-auto-tool-choice --tool-call-parser $T --enable-prefix-caching --attention-backend TRITON_ATTN $EXTRA > $B/logs/server_$1.log 2>&1 &
  S=$!
  for i in $(seq 150); do curl -s -m 2 localhost:8014/health >/dev/null && break; kill -0 $S 2>/dev/null || { echo "server died"; tail -30 $B/logs/server_$1.log; exit 7; }; sleep 3; done
  curl -s -m 2 localhost:8014/v1/models >/dev/null || { echo "server not up"; exit 7; }
fi
date; timeout ${HOLD:-1500} bash -c "$2"; echo "rc $?"; date

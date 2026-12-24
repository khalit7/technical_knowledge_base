# [CARD=0] gpu.sh <7b|none> "<command>": one hold of card 1 (lock gpu1), or of card 0 (lock bench). Starts vLLM on port 8017 (model name "wren"), runs the command in this folder ($PY is Python), stops the server. After lesson 14's gpu.sh.
export KB_SCRATCH=~/kb_data/inference/scratch CUDA_VISIBLE_DEVICES=${CARD:-1} CUDA_DEVICE_ORDER=PCI_BUS_ID HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false
K=gpu1; [ "${CARD:-1}" = 0 ] && K=bench; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; cd "$(dirname "$0")"; B=~/kb_data/rag/l17; export PY="nice -n 15 $HOME/kb_data/rag/l14/venv/bin/python -B"
sh $L acquire $K rag-l17 28800 || exit 9
S=; trap '[ -n "$S" ] && kill -TERM -- -$S 2>/dev/null; sleep 6; [ -n "$S" ] && kill -KILL -- -$S 2>/dev/null; sh $L release $K rag-l17' EXIT
for i in $(seq 60); do u=$(nvidia-smi -i ${CARD:-1} --query-gpu=memory.used --format=csv,noheader,nounits); [ "$u" -lt 1500 ] && break; sleep 5; done
[ "$u" -lt 1500 ] || { echo "card not empty: $u"; exit 8; }
date; M=~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28
if [ "$1" != none ]; then
  PATH=$HOME/kb_data/inference/venv/bin:$PATH setsid nice -n 15 ~/kb_data/inference/venv/bin/vllm serve $M --served-model-name wren --port 8017 --host 127.0.0.1 --dtype bfloat16 --gpu-memory-utilization ${MEM:-.85} --max-model-len ${LEN:-24576} --max-num-seqs ${SEQS:-256} --seed 0 --enable-auto-tool-choice --tool-call-parser hermes --enable-prefix-caching --attention-backend TRITON_ATTN > $B/logs/server.log 2>&1 &
  S=$!
  for i in $(seq 150); do curl -s -m 2 localhost:8017/health >/dev/null && break; kill -0 $S 2>/dev/null || { echo "server died"; tail -30 $B/logs/server.log; exit 7; }; sleep 3; done
  curl -s -m 2 localhost:8017/v1/models >/dev/null || { echo "server not up"; exit 7; }
fi
date; timeout ${HOLD:-1500} bash -c "$2"; echo "rc $?"; date

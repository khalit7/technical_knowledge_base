#!/bin/bash
# Lesson 8: the world serve.sh, on card $CARD and port 8028 with its own process file. Hold the lock of that card first.
# Prints READY, or fails. The process id is in ~/kb_data/agents/world/serve.pid.
B=~/kb_data/agents/world; V=~/kb_data/inference/venv_fast; PORT=8028; L8=~/kb_data/agents/l8; CARD=${CARD:-0}
if [ "$1" = stop ]; then
  p=$(cat $L8/serve.pid) || exit 1; kill -TERM -- -$p 2>/dev/null; for i in $(seq 40); do kill -0 -- -$p 2>/dev/null || { rm -f $L8/serve.pid; echo STOPPED; exit 0; }; sleep 0.5; done; kill -KILL -- -$p; rm -f $L8/serve.pid; echo KILLED; exit 0
fi
case "$2" in
  coder) M="$B/model_coder"; [ -e $B/model_coder/OK ] || (cd $B/model_coder && sha256sum --quiet -c SHA && touch OK) || exit 1;;     # cyankiwi/Qwen3-Coder-30B-A3B-Instruct-AWQ-4bit at cb67b41c, fetched and checked by fetch_coder.sh
  small) M="Qwen/Qwen3.5-4B --revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a --limit-mm-per-prompt {\"image\":0,\"video\":0}";;
  small2) M="Qwen/Qwen2.5-7B-Instruct --revision $(ls ~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots | head -1)";;
  *) echo "which model?"; exit 2;;
esac
[ -e $L8/serve.pid ] && { echo "already serving"; exit 1; }
used=$(nvidia-smi -i $CARD --query-gpu=memory.used --format=csv,noheader,nounits); [ "$used" -lt 500 ] || { echo "card $CARD is busy: $used MiB"; exit 1; }
PATH=$V/bin:$PATH MAX_JOBS=4 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_HOME=$HOME/kb_data/inference/cuda_home/venv_fast HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 CUDA_VISIBLE_DEVICES=$CARD OMP_NUM_THREADS=4 setsid nice -n 15 $V/bin/python -m vllm.entrypoints.cli.main serve $M \
  --served-model-name $2 --host 127.0.0.1 --port $PORT --max-model-len 32768 --max-num-seqs 24 --gpu-memory-utilization 0.92 --enable-prompt-tokens-details --seed 0 > $L8/logs/serve_$2.log 2>&1 &
echo $! > $L8/serve.pid
for i in $(seq 200); do curl -sf 127.0.0.1:$PORT/health > /dev/null && { echo "READY $2 after about $((i*2)) s"; exit 0; }; kill -0 $(cat $L8/serve.pid) 2>/dev/null || { rm -f $L8/serve.pid; echo FAILED; tail -25 $L8/logs/serve_$2.log; exit 1; }; sleep 2; done
echo "FAILED: not ready"; exit 1

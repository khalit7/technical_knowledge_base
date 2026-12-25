#!/bin/bash
# Lesson 1's own server: the same model, revision and settings as the world's serve.sh "small", plus the two flags that let the server read calls itself (used only for tool_choice "auto").
# usage: serve_l1.sh start raw|parser, or stop   raw: as the world's server, the reply is the model's own text. parser: the server cuts the calls out of the text.   Hold the lock gpu1 first. Port 8018, this machine only.
B=~/kb_data/agents/l1; V=~/kb_data/inference/venv_fast; PORT=8018; P=""; [ "$2" = parser ] && P="--enable-auto-tool-choice --tool-call-parser qwen3_xml"
if [ "$1" = stop ]; then p=$(cat $B/serve.pid) || exit 1; kill -TERM -- -$p 2>/dev/null; for i in $(seq 60); do kill -0 -- -$p 2>/dev/null || { rm -f $B/serve.pid; echo STOPPED; exit 0; }; sleep 0.5; done; kill -KILL -- -$p; rm -f $B/serve.pid; echo KILLED; exit 0; fi
[ -e $B/serve.pid ] && { echo "already serving"; exit 1; }
used=$(nvidia-smi -i ${GPU:-1} --query-gpu=memory.used --format=csv,noheader,nounits); [ "$used" -lt 500 ] || { echo "card ${GPU:-1} is busy: $used MiB"; exit 1; }
PATH=$V/bin:$PATH MAX_JOBS=4 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_HOME=$HOME/kb_data/inference/cuda_home/venv_fast HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 CUDA_VISIBLE_DEVICES=${GPU:-1} OMP_NUM_THREADS=4 setsid nice -n 15 $V/bin/python -m vllm.entrypoints.cli.main serve Qwen/Qwen3.5-4B --revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a --limit-mm-per-prompt '{"image":0,"video":0}' \
  --served-model-name small --host 127.0.0.1 --port $PORT --max-model-len 32768 --max-num-seqs 24 --gpu-memory-utilization 0.92 --enable-prompt-tokens-details --seed 0 $P > $B/logs/serve.log 2>&1 &
echo $! > $B/serve.pid
for i in $(seq 200); do curl -sf 127.0.0.1:$PORT/health > /dev/null && { echo "READY after about $((i*2)) s"; exit 0; }; kill -0 $(cat $B/serve.pid) 2>/dev/null || { rm -f $B/serve.pid; echo FAILED; tail -25 $B/logs/serve.log; exit 1; }; sleep 2; done
echo "FAILED: not ready"; exit 1

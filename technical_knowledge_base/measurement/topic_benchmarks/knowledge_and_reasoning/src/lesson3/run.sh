#!/bin/bash
# The run of two_readings.py on the CPU (4 threads). BENCH_MODEL: folder with gguf/ and tasks/; LLAMA_BIN: folder with llama-server; WORK: a folder for the log.
: "${BENCH_MODEL:?}" "${LLAMA_BIN:?}" "${WORK:?}"; export PORT=${PORT:-8977} CUDA_VISIBLE_DEVICES=""; here=$(cd "$(dirname "$0")" && pwd)
nice -n 15 $LLAMA_BIN/llama-server -m $BENCH_MODEL/gguf/qwen3.5-4b-q4km.gguf --no-mmproj -ngl 0 -t 4 -tb 4 -np 1 -c 8192 --host 127.0.0.1 --port $PORT --cache-ram 0 > $WORK/server.log 2>&1 &
S=$!; trap 'kill $S; wait $S 2>/dev/null' EXIT
until curl -sf http://127.0.0.1:$PORT/health > /dev/null; do sleep 1; kill -0 $S 2>/dev/null || { echo "server failed"; exit 1; }; done
python3 $here/two_readings.py $BENCH_MODEL/tasks/mc.jsonl $here/out/two_readings.jsonl

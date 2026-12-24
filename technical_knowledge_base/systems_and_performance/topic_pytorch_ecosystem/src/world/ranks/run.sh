#!/bin/sh
# usage, from the world's folder: sh ranks/run.sh SCRIPT [arguments]     two processes on the CPU (gloo), this computer only
# PY: the python to use. Everything is stopped after 90 seconds, whatever happens.
W="$(cd "$(dirname "$0")/.." && pwd)"; cd "$W" || exit 1
PYTHONPATH="$W:$W/stages:$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 timeout -k 5 90 nice -n 15 "${PY:-python}" -m torch.distributed.run --nproc_per_node 2 --master_addr 127.0.0.1 --master_port $((29600 + $$ % 300)) "$@"

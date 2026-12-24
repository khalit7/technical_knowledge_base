#!/bin/sh
# sh speed.sh OWNER | dry      see speed.py. PY: the course's python. Everything is stopped after 170 seconds.
# With OWNER nothing is started unless both locks name OWNER and no process is on either card; the check is made once, here, before a card is touched. (Lesson 18's speed.sh, with this lesson's program.)
cd "$(dirname "$0")" || exit 1
[ -n "$1" ] || { echo 'usage: sh speed.sh OWNER | dry'; exit 1; }
if [ "$1" = dry ]; then export CUDA_VISIBLE_DEVICES='' GLOO_SOCKET_IFNAME=lo
else
  for l in bench gpu1; do o=$(cut -d' ' -f1 "$HOME/kb_data/inference/scratch/locks/$l/owner" 2>/dev/null | head -1); [ "$o" = "$1" ] || { echo "not run: the lock $l is held by ${o:-nobody}, not by $1"; exit 1; }; done
  busy=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader) || { echo 'not run: nvidia-smi failed'; exit 1; }
  [ -z "$busy" ] || { echo 'not run: other processes are on the cards'; exit 1; }
  export CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=0,1
fi
PYTHONPATH="$PWD/../../../src/model" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 timeout -k 5 170 nice -n 15 "${PY:-python}" -m torch.distributed.run --standalone --nproc_per_node 2 speed.py "$1"

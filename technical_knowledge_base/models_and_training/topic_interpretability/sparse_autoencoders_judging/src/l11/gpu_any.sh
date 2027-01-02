#!/bin/sh
# gpu_any.sh <command...>: one GPU hold on whichever card frees first (card 1 lock gpu1, card 0 lock bench), owner it-l11.
# Same rules as the world's gpu_run.sh (QUIET, >= 6 GB free memory, no other compute process on the card, at most 25 minutes:
# timeout 1480 s, lock touched every 5 minutes, released at the end), but it polls BOTH locks every second instead of waiting
# on one, and never holds both.
export KB_SCRATCH=${KB_SCRATCH:-$HOME/kb_data/inference/scratch} CUDA_DEVICE_ORDER=PCI_BUS_ID
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
while :; do
  while [ -e "$KB_SCRATCH/QUIET" ]; do sleep 30; done
  [ "$(free -g | awk '/Mem:/{print $7}')" -ge 6 ] || { sleep 10; continue; }
  for card in 1 0; do
    lock=bench; [ $card = 1 ] && lock=gpu1
    if sh $L acquire $lock it-l11 0 >/dev/null 2>&1; then
      if [ "$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)" -ne 0 ]; then sh $L release $lock it-l11 >/dev/null; sleep 21; continue; fi
      echo "$(date +%T) card $card: $*"
      ( while sleep 300; do sh $L touch $lock it-l11; done ) & tp=$!
      CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 timeout 1480 nice -n 15 "$@"; rc=$?
      kill $tp; sh $L release $lock it-l11; exit $rc
    fi
  done
  sleep 1
done

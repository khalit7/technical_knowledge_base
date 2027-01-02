#!/bin/sh
# gpu_any.sh <command...>: one GPU hold on whichever card is free first (card 0 under lock "bench", card 1 under lock "gpu1";
# owner it-l15; KB_SCRATCH=~/kb_data/inference/scratch). Waits while QUIET exists; refuses a card with any compute process;
# needs 6 GB free RAM; holds at most 25 minutes (timeout 1480 s), touches the lock every 5 minutes, releases at the end.
owner=it-l15
export KB_SCRATCH=$HOME/kb_data/inference/scratch
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
[ "$(free -g | awk '/Mem:/{print $7}')" -ge 6 ] || { echo "under 6 GB free memory"; exit 3; }
t=0
while :; do
  if [ ! -e "$KB_SCRATCH/QUIET" ]; then
    for card in 1 0; do
      lock=bench; [ "$card" = 1 ] && lock=gpu1
      if sh $L acquire $lock $owner 1 >/dev/null 2>&1; then
        busy=$(nvidia-smi -i $card --query-compute-apps=pid --format=csv,noheader | wc -l)
        if [ "$busy" -eq 0 ]; then
          echo "card $card ($lock) at $(date +%T)"
          ( while sleep 300; do sh $L touch $lock $owner; done ) & tp=$!
          CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=$card OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 timeout 1480 nice -n 15 "$@"; rc=$?
          kill $tp; sh $L release $lock $owner; exit $rc
        fi
        sh $L release $lock $owner >/dev/null
      fi
    done
  fi
  sleep 20; t=$((t+20)); [ $t -ge 7200 ] && { echo "no card in 2 hours"; exit 3; }
done

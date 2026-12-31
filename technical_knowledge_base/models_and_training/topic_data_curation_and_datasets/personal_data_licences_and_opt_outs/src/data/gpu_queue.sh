#!/bin/bash
# dc-l10's GPU queue, LOWEST PRIORITY: runs the jobs in a file one at a time, each in its own hold of lock gpu1
# (owner dc-l10), released between jobs. Before each job it waits until: no QUIET file, gpu1 free, no other process
# waiting for gpu1 (lock.sh acquire gpu1 by anyone else), still so 90 s later, and no compute process on card 1.
# A job line: "train <train.py args>" or "py <script args>" (inference venv).
# usage: gpu_queue.sh <jobs file>
export KB_SCRATCH=${KB_SCRATCH:?set KB_SCRATCH to the shared scratch folder}
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
W=$HOME/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world
S=$HOME/kb_data/data/l10/scripts; LOGD=$HOME/kb_data/data/l10/w/logs
export DC_WORLD=$HOME/kb_data/data/l10/w
others() { pgrep -af "lock.sh acquire gpu1" | grep -v "dc-l10" | grep -v pgrep | wc -l; }
card1() { U=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}'); nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader | grep -c "$U"; }
free_now() { [ ! -e $KB_SCRATCH/QUIET ] && [ ! -d $KB_SCRATCH/locks/gpu1 ] && [ "$(others)" = 0 ] && [ "$(card1)" = 0 ]; }
exec 3< "$1"
while read -r -u 3 kind rest; do
  [ -z "$kind" ] && continue
  name=$(echo $rest | awk '{print $2}')
  if [ "$kind" = train ] && [ -e $DC_WORLD/runs/$name/result.json ]; then continue; fi
  if [ "$kind" = py ] && [ -e "$LOGD/done_$(echo $rest | md5sum | cut -c1-8)" ]; then continue; fi
  if [ "$kind" = sh ]; then (cd ~/kb_data/data/world && nice -n 15 bash -c "$rest") >> $LOGD/sh.log 2>&1; echo "$(date +%H:%M) sh rc=$?" >> $LOGD/queue.log; continue; fi
  while true; do
    # GPU WAIT TIERS (lead, 2026-12-28): l10 waits for gpu1 to stay free 40 s, checked every 5 s
    ok=0; while free_now; do ok=$((ok+5)); [ $ok -ge 40 ] && break; sleep 5; done
    [ $ok -ge 40 ] && break
    sleep 5
  done
  sh $L acquire gpu1 dc-l10 60 || continue
  if [ "$(card1)" != 0 ]; then sh $L release gpu1 dc-l10; sleep 60; continue; fi
  ( while sleep 300; do sh $L touch gpu1 dc-l10; done ) & TP=$!
  start=$(date +%s)
  if [ "$kind" = train ]; then
    log=$LOGD/run_$name.log
    cd ~/kb_data/data/world
    if [ ! -e $DC_WORLD/runs/$name/result.json ]; then
      CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 timeout 1320 env PYTHONPATH=$W venv/bin/python -B $W/train.py $rest > $log 2>&1
    fi
    rc=$?
  else
    log=$LOGD/py_$(echo $rest | md5sum | cut -c1-8).log
    V=${INFER_VENV:?set INFER_VENV to the venv with torch}; CU=$V/lib/python3.12/site-packages/nvidia/cu13
    CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 CUDA_HOME=$CU PATH=$CU/bin:$PATH nice -n 15 timeout 1320 $V/bin/python -B $rest > $log 2>&1
    rc=$?; [ $rc = 0 ] && touch "$LOGD/done_$(echo $rest | md5sum | cut -c1-8)"
  fi
  kill $TP; sh $L release gpu1 dc-l10
  echo "$(date +%H:%M) $kind $name rc=$rc held=$(( $(date +%s)-start ))s" >> $LOGD/queue.log
  sleep 30
done
echo "$(date +%H:%M) QUEUE DONE $1" >> $LOGD/queue.log

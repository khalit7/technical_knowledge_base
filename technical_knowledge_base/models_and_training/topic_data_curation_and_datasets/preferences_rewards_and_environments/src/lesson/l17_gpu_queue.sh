#!/bin/bash
# Lesson 17's GPU jobs on card 1 under lock gpu1 (owner dc-l17), in ONE hold of under 25 minutes: gen, judge 1.5b,
# judge 7b (l17_gpu.py). Wait tier (common_lesson.txt, 2026-12-28): gpu1 must have been free for 105 s, polled every 5 s.
# QUIET stops everything; a job whose output exists is skipped; the lock is touched every 5 minutes.
# Hold guard (lead, 2026-12-30): a hold never passes 25 minutes. Before each job, if the time already held plus the
# job's time limit (900 s) would pass 1,500 s, the lock is released and taken again by the same wait as at the start.
# usage: nohup bash l17_gpu_queue.sh >> ~/kb_data/data/l17/logs/queue.log 2>&1 &
export KB_SCRATCH=~/kb_data/inference/scratch HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1
HERE=$(cd "$(dirname "$0")" && pwd); R=$(git -C "$HERE" rev-parse --show-toplevel); L=$R/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/l17/venv/bin/python; W=~/kb_data/data/l17; ME=dc-l17
card_busy() { U=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}'); nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$U"; }
free_now() { [ -e $KB_SCRATCH/QUIET ] && return 1; sh $L status gpu1 x 2>/dev/null | grep -q "gpu1: free" || return 1; card_busy && return 1; return 0; }
take() {
  while true; do
    t0=$(date +%s); while true; do free_now || t0=$(date +%s); [ $(( $(date +%s) - t0 )) -ge 105 ] && break; sleep 5; done
    sh $L acquire gpu1 $ME 36000 || { echo "no lock"; exit 3; }
    if card_busy || [ -e $KB_SCRATCH/QUIET ]; then sh $L release gpu1 $ME; echo "$(date +%T) busy, waiting"; continue; fi
    return 0
  done; }
hold() { take; start=$(date +%s); ( while sleep 300; do sh $L touch gpu1 $ME; done ) & T=$!; echo "$(date +%T) acquired gpu1"; }
unhold() { kill $T; sh $L release gpu1 $ME; echo "$(date +%T) released gpu1 ($(( $(date +%s) - start )) s held)"; }
job() { local out=$1; shift; [ -s $W/runs/$out ] && { echo "skip $out"; return 0; }
  [ -e $KB_SCRATCH/QUIET ] && { echo "QUIET: stopping"; return 4; }
  if [ $(( $(date +%s) - start + 900 )) -gt 1500 ]; then unhold; hold; fi
  echo "$(date +%T) start $out"
  (cd $HERE && CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 timeout 900 $PY -B l17_gpu.py "$@") > $W/logs/$out.log 2>&1
  local rc=$? want=400; [ $out = gen.jsonl ] && want=200
  local got=$(cat $W/runs/$out 2>/dev/null | wc -l)
  echo "$(date +%T) end $out rc=$rc lines=$got of $want $(tail -1 $W/logs/$out.log | cut -c1-200)"
  # a job counts only when it exited 0 AND wrote every line; otherwise its output is removed and the queue stops
  if [ $rc -ne 0 ] || [ "$got" -ne $want ]; then rm -f $W/runs/$out; echo "FAILED $out"; return 5; fi; }
mkdir -p $W/runs $W/logs
hold
job gen.jsonl gen && job judge_1.5b.jsonl judge 1.5b && job judge_7b.jsonl judge 7b && job judge_1.5b_fp32.jsonl fp32 1.5b && job judge_7b_fp32.jsonl fp32 7b; R=$?
unhold; [ $R -eq 0 ] && echo "ALL DONE" || echo "QUEUE FAILED rc=$R"; exit $R

#!/bin/bash
# Lesson 16's runs on card 1 under lock gpu1 (owner dc-l16), LOWEST priority of the data course: before each acquire,
# wait until gpu1 has been free for 100 s (the course's wait tiers: lower lessons wait less); QUIET stops everything.
# 13 jobs (base, then 4 arms x seeds 0, 1, 2) in 5 holds of at most 3 jobs (under 25 min); a hold is also cut
# short (released, then taken again) if it has lasted 17 minutes. A run whose result.json exists is skipped.
# usage: l16_gpu_queue.sh  (log: ~/kb_data/data/l16/queue.log)
export KB_SCRATCH=~/kb_data/inference/scratch
HERE=$(cd "$(dirname "$0")" && pwd); R=$(git -C "$HERE" rev-parse --show-toplevel); L=$R/.claude/skills/explainer-page/scripts/lock.sh
STEPS=${STEPS:?set STEPS, the training length chosen by the CPU calibration (src/README.md)}
PY=~/kb_data/data/world/venv/bin/python; OUT=~/kb_data/data/l16/runs; ME=dc-l16
free_now() {   # 0 if card 1 is free for us: no QUIET, gpu1 lock free, no compute process on card 1
  [ -e $KB_SCRATCH/QUIET ] && return 1
  sh $L status gpu1 x 2>/dev/null | grep -q "gpu1: free" || return 1
  card_busy && return 1; return 0; }
card_busy() { U=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}'); nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$U"; }
take() {   # GPU wait tier (common_lesson.txt, 2026-12-28): lesson 16 waits until gpu1 has been free for 100 s, polling every 5 s
  while true; do
    t0=$(date +%s); while true; do free_now || t0=$(date +%s); [ $(( $(date +%s) - t0 )) -ge 100 ] && break; sleep 5; done
    sh $L acquire gpu1 $ME 36000 || { echo "no lock"; exit 3; }
    if card_busy || [ -e $KB_SCRATCH/QUIET ]; then sh $L release gpu1 $ME; echo "$(date +%T) busy, waiting"; continue; fi
    return 0
  done; }
run() {  # name, then l16_sft.py arguments
  local name=$1; shift; [ -f $OUT/$name/result.json ] && return 0
  echo "$(date +%T) start $name"
  (cd $HERE && CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 nice -n 15 $PY -B l16_sft.py --name $name "$@") > $OUT/$name.log 2>&1
  echo "$(date +%T) end $name rc=$? $(tail -1 $OUT/$name.log | cut -c1-200)"; }
mkdir -p $OUT
for hold in "base:--base-only correct_s0:--arm,correct,--seed,0,--steps,$STEPS wrong20_s0:--arm,wrong20,--seed,0,--steps,$STEPS" \
            "shuffled20_s0:--arm,shuffled20,--seed,0,--steps,$STEPS neardup30_s0:--arm,neardup30,--seed,0,--steps,$STEPS correct_s1:--arm,correct,--seed,1,--steps,$STEPS" \
            "wrong20_s1:--arm,wrong20,--seed,1,--steps,$STEPS shuffled20_s1:--arm,shuffled20,--seed,1,--steps,$STEPS neardup30_s1:--arm,neardup30,--seed,1,--steps,$STEPS" \
            "correct_s2:--arm,correct,--seed,2,--steps,$STEPS wrong20_s2:--arm,wrong20,--seed,2,--steps,$STEPS shuffled20_s2:--arm,shuffled20,--seed,2,--steps,$STEPS" \
            "neardup30_s2:--arm,neardup30,--seed,2,--steps,$STEPS"; do
  todo=0; for j in $hold; do [ -f $OUT/${j%%:*}/result.json ] || todo=1; done; [ $todo = 0 ] && continue
  take; start=$(date +%s); ( while sleep 300; do sh $L touch gpu1 $ME; done ) & T=$!
  for j in $hold; do
    if [ $(( $(date +%s) - start )) -gt 1020 ]; then kill $T; sh $L release gpu1 $ME; sleep 90; take; start=$(date +%s); ( while sleep 300; do sh $L touch gpu1 $ME; done ) & T=$!; fi
    [ -e $KB_SCRATCH/QUIET ] && { echo "QUIET: stopping"; kill $T; sh $L release gpu1 $ME; exit 4; }
    run ${j%%:*} $(echo ${j#*:} | tr , ' ')
  done
  kill $T; sh $L release gpu1 $ME; echo "$(date +%T) hold done ($(( $(date +%s) - start )) s)"; sleep 90
done
echo "$(date +%T) queue done"

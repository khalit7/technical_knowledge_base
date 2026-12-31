#!/bin/bash
# dc-l14 GPU jobs on card 1, LOWEST priority of the dc- queues: a hold starts only after the gpu1 lock has been seen free
# (no lock, no compute process on card 1, no QUIET file) for 80 s in a row (lead's GPU WAIT TIERS: lessons in number order, l13 70 s, l15 90 s), so lower lessons
# polling takes the card first. One job per hold (at most 25 min), lock touched every 5 min, released after each job.
# Jobs: gen_<style> (rephrase.py, repeated hold after hold until complete), mix_<name> (CPU, no lock: build_mixes.py),
#       <recipe>_s<seed> (a 160M-token sparrow run through train_l14.py; l14_real_s0 is taken from lesson 11's identical
#       run l11_e8_s0 when that exists: same tokens, same seeds, same code, deterministic).
export KB_SCRATCH=~/kb_data/inference/scratch
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
VPY=~/kb_data/inference/venv/bin/python
CU13=~/kb_data/inference/venv/lib/python3.12/site-packages/nvidia/cu13
H=~/kb_data/data/l14
LOG=$H/logs
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
cuheld() { for f in $KB_SCRATCH/locks/*/owner; do [ -f "$f" ] && grep -q '^cu-' "$f" && return 0; done; return 1; }
take() {
  while true; do
    free=0
    while [ $free -lt 80 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l14 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l14; sleep 30; continue; fi
    break
  done
  ( while sleep 300; do sh $L touch gpu1 dc-l14; done ) & T=$!
}
give() { kill $T; sh $L release gpu1 dc-l14; sleep 60; }
for job in "$@"; do
  case "$job" in
  gen_*)
    st=${job#gen_}
    while true; do
      $PY -c "import sys,glob,pandas as pd;n=len(pd.read_parquet('$H/gen/segments.parquet',columns=['seg']));k=(n+3999)//4000;sys.exit(0 if len(glob.glob('$H/gen/$st/shard_*.parquet'))==k else 1)" && break
      take; echo "$(date +%T) start $job"
      th=8; cuheld && th=4
      ( cd $H/scripts && CUDA_HOME=$CU13 PATH=$CU13/bin:$PATH CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=$th \
        timeout 1380 nice -n 15 $VPY -B rephrase.py $st --minutes 18 >> $LOG/gen_$st.log 2>&1 ); rc=$?
      give; echo "$(date +%T) end $job hold rc=$rc"
      [ $rc -ne 0 ] && [ $rc -ne 3 ] && { echo "$(date +%T) $job FAILED rc=$rc, stopping queue"; exit 1; }
    done;;
  mix_*)
    w=${job#mix_}; [ -f $H/work/mix_$w.json ] && { echo "$job done already"; continue; }
    th=6; cuheld && th=4
    ( cd $H/scripts && DC_WORLD=$H/w OMP_NUM_THREADS=$th nice -n 15 $PY -B build_mixes.py $w > $LOG/mix_$w.log 2>&1 ) || { echo "$(date +%T) $job FAILED"; exit 1; }
    echo "$(date +%T) $job done";;
  *)
    [ -f $H/w/runs/$job/result.json ] && { echo "$job done already"; continue; }
    if [ "$job" = l14_real_s0 ] && [ -f ~/kb_data/data/l11/w/runs/l11_e8_s0/result.json ]; then
      mkdir -p $H/w/runs/$job; cp ~/kb_data/data/l11/w/runs/l11_e8_s0/result.json $H/w/runs/$job/result.json
      echo "$(date +%T) $job copied from lesson 11's l11_e8_s0"; continue; fi
    take; echo "$(date +%T) start $job"
    rec=${job%_s*}; seed=${job##*_s}
    ( cd $H/scripts && DC_WORLD=$H/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4 \
      timeout 1440 nice -n 15 $PY -B train_l14.py --name $job --recipe $rec --seed $seed --tokens 160e6 --evals 8 > $LOG/run_$job.log 2>&1 ); rc=$?
    give; echo "$(date +%T) end $job rc=$rc";;
  esac
done
echo "$(date +%T) queue finished"

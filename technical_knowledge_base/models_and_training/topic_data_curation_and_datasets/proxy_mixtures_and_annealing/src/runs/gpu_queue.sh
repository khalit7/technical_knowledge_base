#!/bin/bash
# dc-l12 GPU jobs, one per gpu1 hold, LOWEST priority (after dc-world and lessons 3 to 11): a job starts only after the lock
# has been seen free for 60 s in a row (lead GPU WAIT TIERS: l12 60 s) (anyone else polling for it would have taken it first).
# Card 1 only; refuses while QUIET exists or any compute process is on card 1. Lock touched every 5 min; released after each job.
# Stops at the first job that fails, so nothing later runs on a broken step.
# Jobs: swarm (swarm.py, repeated in holds of at most 21 min until all proxies are done), fit (fit.py, CPU, no lock),
#       proxy_best (swarm.py --best: a proxy on the chosen mix), mix_<name>_s<seed> (train_mix.py, 160M tokens), anneal_s<seed> (anneal.py)
#       proxy_seeds_s<k> (swarm.py --seed k on the SEEDMIX mixes)
# usage: gpu_queue.sh swarm fit proxy_best mix_best_s0 mix_natural_s0 mix_equal_s0 mix_webonly_s0 mix_best_s1 anneal_s0 anneal_s1
export KB_SCRATCH=~/kb_data/inference/scratch
HERE=$(cd "$(dirname "$0")" && pwd)
L=$(git -C "$HERE" rev-parse --show-toplevel)/.claude/skills/explainer-page/scripts/lock.sh
PY=~/kb_data/data/world/venv/bin/python
LOG=~/kb_data/data/l12/logs; RUNS=~/kb_data/data/l12/w/runs
export DC_WORLD=~/kb_data/data/l12/w PYTHONDONTWRITEBYTECODE=1 CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=1 OMP_NUM_THREADS=4
UUID1=$(nvidia-smi -L | awk -F'UUID: ' '/GPU 1:/{sub(/\)/,"",$2);print $2}')
SEEDMIX="webonly natural equal best d31"   # the proxies' own seed spread (coordinator 2026-12-31): 5 mixes at seeds 1 and 2
n_proxies=$($PY -c "import json,os;print(len(json.load(open(os.path.expanduser('~/kb_data/data/l12/work/swarm_mixes.json')))))")
proxies_done() { ls -d $RUNS/proxy_*/result.json 2>/dev/null | wc -l; }
done_already() {
  case "$1" in
    swarm) [ "$(proxies_done)" -ge "$n_proxies" ];;
    fit) [ -f ~/kb_data/data/l12/work/fit.json ];;
    proxy_seeds_s*) k=${1##*_s}; for n in $SEEDMIX; do [ -f $RUNS/proxy_${n}_s$k/result.json ] || return 1; done;;
    *) [ -f $RUNS/$1/result.json ];;
  esac; }
take_lock() {
  while true; do
    free=0
    while [ $free -lt 60 ]; do
      if [ -e $KB_SCRATCH/QUIET ] || [ -d $KB_SCRATCH/locks/gpu1 ] || nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1"; then free=0; else free=$((free+5)); fi
      sleep 5
    done
    out=$(sh $L acquire gpu1 dc-l12 5); echo "$(date +%T) $out"
    case "$out" in acquired*) ;; *) continue;; esac
    if nvidia-smi --query-compute-apps=gpu_uuid --format=csv,noheader | grep -q "$UUID1" || [ -e $KB_SCRATCH/QUIET ]; then
      sh $L release gpu1 dc-l12; sleep 30; continue; fi
    return
  done; }
cd "$HERE"
for job in "$@"; do
  while ! done_already $job; do
    if [ "$job" = fit ]; then
      nice -n 15 $PY -B fit.py > $LOG/fit.log 2>&1 || { echo "$(date +%T) fit FAILED"; exit 1; }; continue; fi
    fr=$(df -BG --output=avail / | tail -1 | tr -dc 0-9); [ "$fr" -lt 110 ] && { echo "$(date +%T) disk $fr GB free, under 110: stopping"; exit 1; }
    take_lock
    ( while sleep 300; do sh $L touch gpu1 dc-l12; done ) & T=$!
    echo "$(date +%T) start $job"
    case "$job" in
      swarm) timeout 1440 nice -n 15 $PY -B swarm.py --budget 1260 >> $LOG/swarm.log 2>&1;;
      proxy_seeds_s*) timeout 1440 nice -n 15 $PY -B swarm.py --only $(echo $SEEDMIX | tr " " ,) --seed ${job##*_s} --budget 1260 >> $LOG/swarm.log 2>&1;;
      proxy_best) timeout 1440 nice -n 15 $PY -B swarm.py --best --budget 1260 >> $LOG/swarm.log 2>&1;;
      mix_*) rec=${job%_s*}; seed=${job##*_s}
             timeout 1440 nice -n 15 $PY -B train_mix.py --name $job --recipe $rec --seed $seed --tokens 160e6 --evals 8 > $LOG/run_$job.log 2>&1;;
      anneal_*) timeout 1440 nice -n 15 $PY -B anneal.py --seed ${job##*_s} > $LOG/run_$job.log 2>&1;;
    esac
    rc=$?; kill $T; sh $L release gpu1 dc-l12
    echo "$(date +%T) end $job rc=$rc"
    [ $rc -ne 0 ] && { echo "$(date +%T) $job FAILED, queue stopped"; exit 1; }
    sleep 60
  done
done
echo "$(date +%T) queue finished"

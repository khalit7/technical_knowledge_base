#!/bin/bash
# Builds and runs the programs of lesson 21 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [puzzle|source|waits|timeline|more|pool|race|places|tools|printed]   (nothing: all but printed). printed: build the page first; it cuts the listings out of the built page and runs them (printed.py).
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l21/build; mkdir -p "$B" "$H/out"; cd "$B"; what=${*:-puzzle source waits timeline more pool race places tools}
starts() { k=$1; shift; for s in $(seq $k); do echo "start $s"; card "$@" 2>/dev/null || exit 1; done; }
keep() { "${@:2}" > "$B/$1.txt" && cp "$B/$1.txt" "$H/out/$1.txt" && echo "$1 done"; }
puzzle() { sed '/cudaStreamWaitEvent/d' "$H/two_queues.cu" > no_wait.cu; sed '/cudaStreamWaitEvent(copies/d' "$H/two_queues.cu" > one_wait.cu; cp "$H/two_queues.cu" both_waits.cu
  for f in no_wait one_wait both_waits; do sed 's/17, 8000/17, 20000/' $f.cu > ${f}_long.cu; done
  for f in no_wait one_wait both_waits; do nvcc -arch=sm_120 $f.cu -o $f && nvcc -arch=sm_120 ${f}_long.cu -o ${f}_long || exit 1; done
  echo "== no_wait"; starts 10 ./no_wait; for f in one_wait both_waits no_wait_long one_wait_long both_waits_long; do echo "== $f"; starts 3 ./$f; done; }
source_() { sed '0,/cudaEventSynchronize/{/cudaEventSynchronize/d}' "$H/source.cu" > source_early.cu; tac "$H/source.cu" | sed '0,/cudaEventSynchronize/{/cudaEventSynchronize/d}' | tac > read_early.cu; cp "$H/source.cu" source.cu
  for f in source source_early read_early; do nvcc -arch=sm_120 $f.cu -o $f || exit 1; echo "== $f"; starts 3 ./$f; done; }
prog() { nvcc -O3 -arch=sm_120 -std=c++17 "$H/$1.cu" -o $1 && starts 3 ./$1; }
pool() { for a in agree "agree record"; do echo "== $a"; starts 3 python "$H/pool.py" $a; done; }
race() { nvcc -O3 -arch=sm_120 -std=c++17 "$H/race.cu" -o race || exit 1; for a in places event "rounds 0 20" "rounds 3 20" "one 8000 5" "one 20000 5"; do echo "== $a"; card ./race $a 2>/dev/null || exit 1; done; }
places() { card python "$H/pool_places.py" 2>/dev/null; }
tools() { nvcc --version | sed -n 4p; python -c 'import torch; print("torch", torch.__version__)'; nvidia-smi -i 0 --query-gpu=name,driver_version,pcie.link.gen.max,pcie.link.width.current --format=csv,noheader; date +%F; }
for w in $what; do case $w in source) keep source source_;; waits|timeline|more) keep $w prog $w;; printed) python "$H/printed.py";; *) keep $w $w;; esac; done

#!/bin/bash
# Builds and runs the programs of lesson 24 on card 0, text in out/. Needs CARD_NAME and the course's tools (~/kb_data/cuda/env.sh). usage: bash run.sh [cases|timeline|counters|tiny|atlas]
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l24/build; mkdir -p "$B" "$H/out"; cd "$H"
scrub() { grep -vE '^(acquired|released) |^==PROF==|127\.0\.0\.1' | sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g; s/^\[[0-9:.]+\]\[[0-9]+\]//; s/ +$//"; }
for f in batches batches_right largest largest_right halvings halvings_right barrier room; do nvcc -arch=sm_120 $f.cu -o "$B/$f" || exit 1; done
sed "/__syncthreads/d" largest_right.cu > "$B/no_barrier.cu"; nvcc -arch=sm_120 "$B/no_barrier.cu" -o "$B/no_barrier" || exit 1
for w in ${*:-cases timeline counters tiny atlas}; do case $w in
cases) card bash on_card.sh "$B" 2>&1 | scrub > out/cases.txt;;
timeline) (cd "$B" && tline profile -t cuda --force-overwrite=true -o guard python "$H/guard.py" record >/dev/null 2>&1; N="$KC/tools/nsight_compute/host/target-linux-x64/nsys"; "$N" stats --report cuda_gpu_sum --force-export=true guard.nsys-rep 2>/dev/null) | scrub > out/timeline.txt; python3 spans.py "$B/guard.sqlite" > out/spans.txt;;
counters) (cd "$B" && prof --print-units base --metrics "$(tr -d '\n ' < "$H/counters.txt")" ./room once) 2>&1 | scrub > out/counters.txt;;
tiny) for s in 1 2 3; do card python tiny.py; done 2>&1 | scrub | grep "largest difference" > out/tiny.txt;;
atlas) bash atlas.sh "$B" 2>&1 | scrub > out/atlas.txt;;
esac; echo "$w done"; done

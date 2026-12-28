#!/bin/bash
# Builds and runs the programs of lesson 6 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [stopwatch|first|pause|rest|queued|spread|ladder|order|plain|data|count|sizes|between|fine|empty|bigger|speeds|registers|shapes|clock|util|check|torch|tools]   (nothing: all). Each three program starts, one after the other in the file; check: one.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l6/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-stopwatch first pause rest queued spread ladder order plain data count sizes between fine empty bigger speeds shapes clock util check registers torch tools}
nvcc -arch=sm_120 stopwatch.cu -o "$B/stopwatch" && nvcc -arch=sm_120 -std=c++17 cases.cu -o "$B/cases" || exit 1
starts() { o=$1; k=$2; shift 2; for s in $(seq $k); do echo "start $s"; card "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "$H/out/$o.txt"; }
for w in $what; do case $w in
stopwatch) starts stopwatch 3 "$B/stopwatch";;
first) starts first 3 "$B/cases" first; CUDA_MODULE_LOADING=EAGER starts first_eager 3 "$B/cases" first;;
registers) ( mkdir -p "$B/reg"; cd "$B/reg"; nvcc -arch=sm_120 -cubin "$H/registers/kernels.cu" -o k.cubin && cp k.cubin w_orig.cubin && python "$H/registers/patch.py" && g++ -O2 -std=c++17 -I"$CUDA_HOME/include" "$H/registers/run.cpp" -o run -l:libcuda.so.1 ) || exit 1; cd "$B/reg"; starts registers 3 ./run w_orig w_chainR4 o_orig o_chainR5 o_two o_two5; cd "$H";;
count) prof --metrics smsp__inst_executed.sum,smsp__cycles_active.avg "$B/cases" count 2>/dev/null | grep -E "^ *(work|fill)|inst_exec|cycles" | sed "s/, Context.*//; s/^  *//" > out/count.txt;;
check) starts check 1 "$B/cases" check;;
torch) starts torch 3 python "$H/first.py";;
tools) { nvcc --version | sed -n 4p; g++ --version | head -1; python -c 'import torch; print("torch", torch.__version__)'; nvidia-smi -i 0 --query-gpu=name,driver_version,power.limit --format=csv,noheader; date +%F; } > out/tools.txt;;
*) starts $w 3 "$B/cases" $w;;
esac; echo "$w done"; done

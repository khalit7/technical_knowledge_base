#!/bin/bash
# Builds and runs the programs of lesson 15 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [one|page|ladder|last|types|clock|counts|ldgsts|stalls|ticks|sass|errors|memory|listings|tools]   (nothing: all). Times: three program starts. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l15/build; mkdir -p "$B/links" "$H/out"; cd "$H"; what=${*:-one page ladder last types clock counts ldgsts stalls ticks sass errors memory listings tools}
ln -sf "$CUDA_HOME/lib/libcublas.so.13" "$B/links/libcublas.so"; BL="-L$B/links -lcublas -Xlinker -rpath=$CUDA_HOME/lib"
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; }
b15() { nvcc -w -arch=sm_120 -std=c++17 "$1.cu" $2 $BL -o "$B/$1" || exit 1; }
short() { grep -E '^  [a-z].*\(|__|rror' | sed -E 's/, Context.*//; s/\(const[^)]*\)//; s/\(float ?\*[^)]*\)//; s/ +/ /g'; }
for w in $what; do case $w in
one) nvcc -arch=sm_120 one_product.cu -o "$B/one_product" && card "$B/one_product" 2>/dev/null > out/one.txt || exit 1;;
page) nvcc -arch=sm_120 -Xptxas -v matmul_tensor.cu $BL -o "$B/matmul_tensor" 2>&1 | grep -o "Compiling entry function '[^']*'\|Used [0-9]* registers\|[0-9]* bytes smem" > out/build.txt; three page card "$B/matmul_tensor";;
ladder) b15 ladder; three ladder card "$B/ladder";;
last) b15 last_round; three last card "$B/last_round"; (cd "$B" && ONCE=1 prof --print-units base --metrics sm__cycles_elapsed.max,sm__cycles_active.avg ./last_round 2>&1 | short) > out/last_counts.txt;;
types) b15 types; three types card "$B/types";;
clock) b15 clock -l:libnvidia-ml.so.1; card "$B/clock" 2>/dev/null > out/clock.txt || exit 1;;
counts) b15 ladder; (cd "$B" && ONCE=1 prof --print-units base --metrics l1tex__m_xbar2l1tex_read_bytes.sum,dram__bytes_op_read.sum,smsp__inst_executed.sum,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_shared_ld.sum,sm__cycles_elapsed.max,sm__cycles_active.avg,smsp__issue_active.avg.pct_of_peak_sustained_active ./ladder 2>&1 | short) > out/counts.txt;;
ldgsts) b15 ladder; (cd "$B" && ONCE=1 prof --print-units base --metrics sm__sass_inst_executed_op_ldgsts.sum ./ladder 2>&1 | short | head -2) > out/ldgsts.txt;;
stalls) b15 ladder; (cd "$B" && ONCE=1 prof --print-units base --metrics group:smsp__pcsamp_warp_stall_reasons ./ladder 2>&1 | short | grep -v ' 0$') > out/stalls.txt;;
ticks) b15 types; (cd "$B" && ONCE=1 prof --print-units base --metrics smsp__inst_executed.sum,sm__cycles_active.avg ./types 2>&1 | short) > out/ticks.txt;;
sass) nvcc -w -arch=sm_120 -std=c++17 ../../../libraries_and_tensor_cores/src/lesson14/distance.cu $BL -o "$B/distance14" && { cuobjdump -sass "$B/distance14" | grep FFMA | grep -v reuse | head -1 | sed -E "s/ +/ /g; s| /\* 0x.*||" > out/ffma.txt; }; cuobjdump -sass "$B/one_product" | grep HMMA | sed -E 's/ +/ /g; s| /\* 0x.*||' > out/sass.txt; for k in types matmul_tensor; do echo "$k"; cuobjdump -sass "$B/$k" | grep -oE '([HQI]MMA|LDSM|LDG|STS)\.[A-Z0-9.]+' | sort | uniq -c; done >> out/sass.txt;;
errors) for k in 1 2 3; do echo "WHAT=$k"; nvcc -arch=sm_120 -DWHAT=$k no_such.cu -o "$B/no" 2>&1 | sed -E 's|/tmp/[^ ,]*/|/tmp/|g'; done > out/errors.txt;;
memory) (memcheck "$B/one_product"; ONCE=1 memcheck "$B/ladder") 2>&1 | grep 'ERROR SUMMARY' > out/memory.txt; cat out/memory.txt;;
listings) python3 -B check_listings.py "$B" "bash $KC/card_run.sh 0" > "$B/listings.txt"; r=$?; cp "$B/listings.txt" out/listings.txt; [ $r = 0 ] || exit 1;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; date +%F; } > out/tools.txt;;
esac; done

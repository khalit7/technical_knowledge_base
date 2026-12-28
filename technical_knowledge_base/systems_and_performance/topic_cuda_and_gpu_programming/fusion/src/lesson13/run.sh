#!/bin/bash
# Builds and runs the programs of lesson 13 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [page|check|memory|sizes|counts|warm|digit|whole|twice|long|chain|longcounts|torch|torchmore|listings|tools]   (nothing: all). Times: three program starts. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l13/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-page check memory sizes counts warm digit whole twice long longcounts chain torch torchmore listings tools}
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; }
b17() { nvcc -w -arch=sm_120 -std=c++17 "$1.cu" -o "$B/$1" "${@:2}" || exit 1; }
short() { grep -E '^rows|^  [a-z].*\(|bytes|inst_exec|rror' | sed -E 's/, Context.*//; s/\(const[^)]*\)//; s/ +/ /g'; }
for w in $what; do case $w in
page) nvcc -arch=sm_120 fusion.cu -o "$B/fusion" && three page card "$B/fusion";;
check) b17 check; card "$B/check" 2>/dev/null > out/check.txt || exit 1;;
memory) b17 check; memcheck --padding 4096 "$B/check" 2>&1 | grep 'ERROR SUMMARY' > out/memory.txt; cat out/memory.txt;;
sizes) b17 sizes; three sizes card "$B/sizes";;
counts) b17 sizes; (cd "$B" && KIT_ONCE=1 prof --metrics dram__bytes_op_read.sum,dram__bytes_op_write.sum,l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed.sum ./sizes 2>&1 | short) > out/counts.txt;;
warm) b17 warm; (cd "$B" && prof --cache-control none --metrics dram__bytes_op_read.sum,dram__bytes_op_write.sum ./warm 2>&1 | short) > out/warm.txt;;
digit) for o in "" -fmad=false; do b17 last_digit $o; echo "nvcc -arch=sm_120 $o"; card "$B/last_digit" 2>/dev/null || exit 1; done > out/digit.txt;;
whole) nvcc -arch=sm_120 whole_sum.cu -o "$B/whole_sum" && three whole card "$B/whole_sum";;
twice) b17 twice; three twice card "$B/twice";;
long) for c in 64 1024 4096 8192 16384; do nvcc -w -arch=sm_120 -std=c++17 -DC=$c -Xptxas -v long_rows.cu -o "$B/long$c" 2>&1 | grep -E "entry function.*joined|spill|Used" | grep -A2 joined | sed "s/^/$c | /; s/ptxas info *: *//"; done > out/long_build.txt; three long card bash -c "for c in 64 1024 4096 8192 16384; do $B/long\$c; done";;
longcounts) for c in 64 1024 4096 8192 16384; do nvcc -w -arch=sm_120 -std=c++17 -DC=$c long_rows.cu -o "$B/longc$c" || exit 1; echo "rows of $c"; (cd "$B" && KIT_ONCE=1 prof --metrics dram__bytes_op_read.sum,dram__bytes_op_write.sum,l1tex__m_xbar2l1tex_read_bytes.sum,l1tex__t_bytes_pipe_lsu_mem_local_op_ld.sum,l1tex__t_bytes_pipe_lsu_mem_local_op_ld_lookup_miss.sum ./longc$c 2>&1 | short); done > "$B/lc.txt"; cp "$B/lc.txt" out/long_counts.txt;;
chain) b17 chain; three chain card "$B/chain";;
torch) nvcc -w -arch=sm_120 --cudart=none -shared -Xcompiler -fPIC joined_lib.cu -o "$B/libjoined.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib" || exit 1; three torch card python torch_lines.py "$B/libjoined.so"; sed -i -E '/kernels,/{s/void at::native::([a-z_]*kernel[a-z_]*)<[^;]*/\1 /g}' out/torch.txt;;
torchmore) { echo "== count"; prof --target-processes all --metrics dram__bytes_op_read.sum,l1tex__m_xbar2l1tex_read_bytes.sum python torch_more.py count 2>/dev/null | grep -E '^ +triton|^ +(dram|l1tex)__' | sed -E 's/, Context.*//; s/ +/ /g' | grep -A2 '^ triton'; echo "== names"; card python torch_more.py names 2>/dev/null; } > out/torch_more.txt;;
listings) python3 -B check_listings.py "$B" "bash $KC/card_run.sh 0" > "$B/listings.txt"; r=$?; cp "$B/listings.txt" out/listings.txt; [ $r = 0 ] || exit 1;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch; print("torch", torch.__version__)'; date +%F; } > out/tools.txt;;
esac; done

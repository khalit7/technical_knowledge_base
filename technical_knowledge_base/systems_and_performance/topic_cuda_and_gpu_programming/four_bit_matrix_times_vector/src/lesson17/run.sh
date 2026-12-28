#!/bin/bash
# Builds and runs the programs of lesson 17 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [page|bits|vectors|torch|check|memory|counts|vcounts|more|group|steps|listings|tools]   (nothing: all). Times: three program starts. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l17/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-page bits vectors torch check memory counts vcounts more group steps several listings tools}
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; }
b17() { nvcc -w -O3 -arch=sm_120 -std=c++17 "$1.cu" -o "$B/$1" || exit 1; }
short() { grep -E '^  [a-z].*\(|bytes|inst_exec|cycles|accesses|rror' | sed -E 's/, Context.*//; s/\(const.*\) \(/ (/; s/ +/ /g'; }
for w in $what; do case $w in
page) nvcc -O3 -arch=sm_120 four_bits.cu -o "$B/four_bits" && three page card "$B/four_bits";;
bits|vectors|more) b17 $w; three $w card "$B/$w";;
torch) three torch card python vectors.py;;
check) b17 check; card "$B/check" 2>/dev/null > out/check.txt || exit 1; cat out/check.txt;;
memory) b17 check; memcheck --padding 4096 "$B/check" 2>&1 | grep 'ERROR SUMMARY' > out/memory.txt; cat out/memory.txt;;
counts) b17 bits; (cd "$B" && KIT_ONCE=1 prof --metrics dram__bytes_op_read.sum,smsp__inst_executed.sum,sm__cycles_active.avg,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum ./bits 2>&1 | short) > out/counts.txt;;
vcounts) b17 vectors; (cd "$B" && KIT_ONCE=1 prof --metrics dram__bytes_op_read.sum,smsp__inst_executed.sum,sm__cycles_active.avg,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum,l1tex__m_xbar2l1tex_read_bytes.sum ./vectors 2>&1 | short) > out/vector_counts.txt;;
steps) nice -n 15 python steps.py > out/steps.txt;;
several) nvcc -O3 -arch=sm_120 several.cu -o "$B/several" && three several card "$B/several"; nvcc -O3 -arch=sm_120 -Xptxas -v several.cu -o "$B/x" 2>&1 | grep -o "Used [0-9]* registers\|[0-9]* bytes stack frame" > out/several_build.txt;;
group) nice -n 15 python group.py > out/group.txt;;
listings) python3 -B check_listings.py "$B" "bash $KC/card_run.sh 0" > "$B/listings.txt"; r=$?; cp "$B/listings.txt" out/listings.txt; [ $r = 0 ] || exit 1;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch; print("torch", torch.__version__)'; date +%F; } > out/tools.txt;;
esac; done

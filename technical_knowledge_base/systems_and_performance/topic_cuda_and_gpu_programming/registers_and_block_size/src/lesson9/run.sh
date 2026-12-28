#!/bin/bash
# Builds and runs the programs of lesson 9 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [shapes|wait|curve|start|work|odd|rooms|fair|load|jump|short|ends|reads|regs|regs2|random|spill|counts|ask|fits|rules|ptxas|bounds|listings|tools]   (nothing: all). Times: three program starts. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l9/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-shapes wait curve start work odd rooms fair load jump short ends reads regs regs2 random spill counts ask fits rules ptxas bounds listings tools}
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; }
patch() { sed "s/P = 8;/P = $1;/" matmul_patch.cu > "$B/patch$1.cu"; nvcc -arch=sm_120 -Xptxas -v ${2:+-maxrregcount=$2} "$B/patch$1.cu" -o "$B/patch$1_$2" 2>&1 | grep -E "spill|Used" | sed 's/^ptxas info *: *//; s/^ *//' | tr '\n' ' '; }
for w in $what; do echo "$w" >&2; case $w in
shapes) nvcc -arch=sm_120 launch_shapes.cu -o "$B/launch_shapes" && three shapes card "$B/launch_shapes" || exit 1;;
wait) nvcc -arch=sm_120 wait.cu -o "$B/wait" && three wait card "$B/wait" || exit 1;;
curve|start|work|odd|rooms) nvcc -arch=sm_120 -std=c++17 cases.cu -o "$B/cases" && three $w card "$B/cases" $w || exit 1;;
fair|load|jump|short|ends) nvcc -arch=sm_120 -std=c++17 more.cu -o "$B/more" && three $w card "$B/more" $w || exit 1;;
reads) prof --metrics smsp__inst_executed_op_shared_ld.sum "$B/more" fair 2>/dev/null | grep -E 'patch<|patch\(|^ +smsp__' | sed 's/  */ /g; s/, Context.*//' | paste -d'|' - - | sort -u | sed 's/^ *void //; s/(const.*sum inst / | /' > "$B/reads.txt"; cp "$B/reads.txt" out/reads.txt;;
regs) for pc in "8 " "8 255" "8 160" "8 128" "8 112" "8 80" "8 72" "8 64" "8 48" "8 32" "4 "; do set -- $pc; i=$(patch $1 $2); for s in 1 2 3; do echo "P $1 | cap ${2:-none} | $(card "$B/patch$1_$2" 2>/dev/null) | $i"; done; done > "$B/regs.txt"; cp "$B/regs.txt" out/regs.txt;;
regs2) i=$(patch 2); for s in 1 2 3; do echo "P 2 | cap none | $(card "$B/patch2_" 2>/dev/null) | $i"; done > "$B/regs2.txt"; cp "$B/regs2.txt" out/regs2.txt;;
random) for p in 2 4 8; do sed "s/P = 8;/P = $p;/; s/A\[i\] = i \* 7LL % 23 - 11/A[i] = rand() \/ (RAND_MAX \/ 2.0f) - 1/; s/B\[i\] = i \* 5LL % 19 - 9/B[i] = rand() \/ (RAND_MAX \/ 2.0f) - 1/; s/!(C\[row \* n + col\] == right)/!(fabsf(C[row * n + col] - right) < 0.001f)/" matmul_patch.cu > "$B/rn.cu"; nvcc -arch=sm_120 "$B/rn.cu" -o "$B/rn"; for s in 1 2 3; do echo "random, P $p | $(card "$B/rn" 2>/dev/null)"; done; done > "$B/random.txt"; cp "$B/random.txt" out/random.txt;;
spill) for pc in "8 " "8 64"; do set -- $pc; echo "== P $1, cap ${2:-none}"; prof --launch-count 1 --metrics smsp__inst_executed.sum,smsp__inst_executed_op_local_ld.sum,smsp__inst_executed_op_local_st.sum,sm__warps_active.avg.per_cycle_active,sm__cycles_elapsed.max "$B/patch$1_$2" 2>/dev/null | grep -E '^ +[a-z]+__' | sed 's/  */ /g'; done > "$B/spill.txt"; cp "$B/spill.txt" out/spill.txt;;
counts) nvcc -arch=sm_120 -std=c++17 counts.cu -o "$B/counts" || exit 1; prof --metrics sm__average_inst_latency_pipe_lsu_mem_lg_cmd_read.ratio,sm__warps_active.avg.per_cycle_active,smsp__issue_active.avg.pct_of_peak_sustained_active,sm__cycles_elapsed.max,sm__cycles_elapsed.avg.per_second,dram__bytes_op_read.sum "$B/counts" 2>/dev/null > "$B/counts.raw"; grep -E 'square_all\(|^ +[a-z]+__' "$B/counts.raw" | sed 's/  */ /g; s/, Context.*//' > out/counts.txt;;
ask) nvcc -arch=sm_120 ask.cu -o "$B/ask" && card "$B/ask" 2>/dev/null > out/ask.txt || exit 1;;
fits) nvcc -arch=sm_120 -std=c++17 fits.cu -o "$B/fits" 2>/dev/null; card "$B/fits" 2>/dev/null > out/fits.txt || exit 1;;
rules) g++ -O1 -I"$CUDA_HOME/include" occ_check.cpp -o "$B/occ" && "$B/occ" > out/rules.txt || exit 1;;
ptxas) nvcc -arch=sm_120 -Xptxas -v matmul_patch.cu -o "$B/x" 2>&1 | grep -v "Compile time" > out/ptxas.txt; echo "tiled_regs $(nvcc -arch=sm_120 -Xptxas -v ../../../shared_memory/src/lesson8/matmul_tiled.cu -o "$B/x" 2>&1 | grep -oE "Used [0-9]+" | cut -c6-)" > out/tiled.txt;;
bounds) export -f card; bash bounds.sh "$B" > "$B/bounds.txt"; cp "$B/bounds.txt" out/bounds.txt;;
listings) python3 -B check_listings.py "$B" "bash $KC/card_run.sh 0" > "$B/listings.txt"; r=$?; cp "$B/listings.txt" out/listings.txt; [ $r = 0 ] || exit 1;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; date +%F; } > out/tools.txt;;
esac; done

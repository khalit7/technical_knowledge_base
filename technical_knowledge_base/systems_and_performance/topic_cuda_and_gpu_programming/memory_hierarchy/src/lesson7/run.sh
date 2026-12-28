#!/bin/bash
# Builds and runs the programs of lesson 7 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [puzzle|every|size|shapes|layout|lookup|stretched|blocks|host|torch|near|contiguous|counts|pattern|hot|more|moreclock|morecounts|command|tools]   (nothing: all). Times: three program starts, one after the other in the file. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l7/build; mkdir -p "$B" "$H/out"; cd "$H"; M2=${MORE:-rows small bias speed points tables quarters far sorted}; T="every size shapes layout lookup stretched blocks"; what=${*:-puzzle $T host torch near contiguous counts pattern hot more moreclock morecounts command tools}
nvcc -arch=sm_120 puzzle.cu -o "$B/puzzle" && nvcc -arch=sm_120 -std=c++17 cases.cu -o "$B/cases" && nvcc -arch=sm_120 -std=c++17 pattern.cu -o "$B/pattern" && nvcc -arch=sm_120 -std=c++17 near.cu -o "$B/near" && nvcc -arch=sm_120 -std=c++17 lines.cu -o "$B/lines" && nvcc -arch=sm_120 -std=c++17 more.cu -o "$B/more" && g++ -O2 host.cpp -o "$B/host" &&
nvcc -arch=sm_120 --cudart=none -shared -Xcompiler -fPIC sums_lib.cu -o "$B/libsums.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib" || exit 1
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; cat "out/$o.txt"; }
M=dram__bytes_op_read.sum,dram__bytes_op_write.sum,l1tex__m_xbar2l1tex_read_bytes_mem_lg_op_ld.sum,l1tex__m_l1tex2xbar_write_bytes_mem_lg_op_st.sum,l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum,l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum,sm__cycles_elapsed.max
count() { o=$1; n=$2; shift 2; (cd "$B" && KIT_ONCE=1 prof "$@" > $o.count 2>&1) || { tail -3 "$B/$o.count"; exit 1; }; python counts.py $n < "$B/$o.count" > out/$o.count.txt; cat out/$o.count.txt; }
for w in $what; do case $w in
puzzle) three puzzle card "$B/puzzle";;
every|size|shapes|layout|lookup|stretched|blocks) three $w card "$B/cases" $w;;
more) for g in $M2; do three more_$g card "$B/more" $g; done;;
command) (cd "$B" && ncu() { prof "$@"; } && . "$H/command.sh") 2>/dev/null | grep -E '^ +(dram__|l1tex__|Metric Name)' > out/command.txt; cat out/command.txt;;     # the page's own command; on this computer ncu needs the course's wrapper for the right to read the counters
moreclock) three more_clock card "$B/more" clock;;
morecounts) for g in ${MORE:-rows bias points tables far sorted}; do count more_$g 1 --metrics $M ./more $g; done;;
host) three host nice -n 15 "$B/host";;
torch) three torch card python torch_sums.py "$B/libsums.so";;
near) three near card "$B/near"; three lines card "$B/lines"; for p in near lines; do count $p 1 --metrics l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum,smsp__inst_executed_op_shared_ld.sum,sm__cycles_elapsed.max ./$p; done;;
contiguous) card python contiguous.py 2>/dev/null > out/contiguous.txt || exit 1; card python attention_ways.py 2>/dev/null > out/attention_ways.txt || exit 1; cat out/contiguous.txt out/attention_ways.txt;;
counts) for g in ${GROUPS_:-every shapes layout lookup stretched blocks}; do count $g $(case $g in layout|stretched|blocks) echo 2;; *) echo 1;; esac) --metrics $M ./cases $g; done;;
pattern) count pattern 1 --metrics l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum,l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum ./pattern;;
hot) count size 3 --cache-control none --metrics dram__bytes_op_read.sum,l1tex__m_xbar2l1tex_read_bytes_mem_lg_op_ld.sum ./cases size;;     # three launches each, the caches are not emptied between them, the last one counts
tools) { nvcc --version | sed -n 4p; g++ --version | head -1; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch; print("torch", torch.__version__)'; "$KC/tools/nsight_compute/ncu" --version 2>/dev/null | tail -1; date +%F; } > out/tools.txt; cat out/tools.txt;;
*) echo "no part $w"; exit 2;;
esac; done

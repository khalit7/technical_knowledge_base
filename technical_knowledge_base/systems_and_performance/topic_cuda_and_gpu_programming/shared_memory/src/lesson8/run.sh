#!/bin/bash
# Builds and runs the programs of lesson 8 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [page|exact|times|data|torch|counts|reuse|sizes|too_many|limits|dynamic|async|sass|listings|tools]   (nothing: all). Times: three program starts. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l8/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-page exact times data torch counts reuse sizes too_many limits dynamic async sass listings tools}
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; }
build() { nvcc -arch=sm_120 -std=c++17 measure.cu -o "$B/measure" -L"$CUDA_HOME/lib" -l:libcublas.so.13 -Xlinker -rpath="$CUDA_HOME/lib" 2>/dev/null || exit 1; }
for w in $what; do case $w in
page) for p in plain tiled transposed; do nvcc -arch=sm_120 matmul_$p.cu -o "$B/matmul_$p" || exit 1; done; sed 's/W = 32;/W = 33;/' matmul_transposed.cu > "$B/matmul_33.cu"; nvcc -arch=sm_120 "$B/matmul_33.cu" -o "$B/matmul_33" || exit 1
  card bash -c "for p in plain tiled transposed 33; do echo \"== \$p\"; $B/matmul_\$p; done" 2>/dev/null > out/page.txt || exit 1;;
exact) nvcc -arch=sm_120 -std=c++17 exact.cu -o "$B/exact" && card "$B/exact" 2>/dev/null > out/exact.txt || exit 1;;
times) build; three times card "$B/measure";;
data) nvcc -arch=sm_120 -std=c++17 data.cu -o "$B/data" -L"$CUDA_HOME/lib" -l:libcublas.so.13 -Xlinker -rpath="$CUDA_HOME/lib" && three data card "$B/data" || exit 1;;
torch) nvcc -arch=sm_120 --cudart=none -shared -Xcompiler -fPIC matmul_lib.cu -o "$B/libmatmul.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib" 2>/dev/null || exit 1; three torch card python torch_matmul.py "$B/libmatmul.so";;
counts) build; M=dram__bytes_op_read.sum,l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed.sum,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_shared_ld.sum,l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum,l1tex__data_pipe_lsu_wavefronts_mem_shared_op_st.sum,l1tex__data_bank_conflicts_pipe_lsu_mem_shared_op_ld.sum,l1tex__data_pipe_lsu_wavefronts_mem_shared_op_ld.sum,sm__cycles_elapsed.max
  (cd "$B" && for g in plain tiles 4 turned; do KIT_ONCE=1 prof --metrics $M ./measure $g || exit 1; done > counts.raw 2>&1) || { tail -3 "$B/counts.raw"; exit 1; }; python counts.py < "$B/counts.raw" > out/counts.txt;;
reuse) nvcc -arch=sm_120 reuse.cu -o "$B/reuse" && prof --metrics l1tex__m_xbar2l1tex_read_bytes.sum,l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum,l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum,l1tex__t_sectors_pipe_lsu_mem_global_op_ld_lookup_hit.sum "$B/reuse" 2>&1 | grep -E '^  void|^    l1tex|error|Error' | sed -E 's/\(const.*int\) //; s/, Context.*//' > out/reuse.txt;;
sizes) nvcc -arch=sm_120 l2_sizes.cu -o "$B/l2_sizes" && prof --metrics dram__bytes_op_read.sum "$B/l2_sizes" 2>&1 | grep -E '^size|^    dram|error|Error' > out/l2_sizes.txt;;
limits) nvcc -arch=sm_120 limits.cu -o "$B/limits" && card "$B/limits" 2>/dev/null > out/limits.txt || exit 1; card env CUDA_LOG_FILE=stdout "$B/limits" 2>/dev/null | sed -E 's/^\[[0-9:.]+\]\[[0-9]+\]/[time][process]/' | grep -B2 -E "^(plain \| 80 \| 64|plain \| 64 \| 1 )" > out/limits_log.txt; nvcc -arch=sm_120 static_limit.cu -o "$B/static_limit" 2>&1 | grep ptxas > out/static_limit.txt;;
too_many) sed -E 's|dim3 grid\([^;]*;|dim3 grid((cols + 63) / 64, (rows + 63) / 64), block(64, 64);|' matmul_plain.cu > "$B/too_many.cu"; nvcc -arch=sm_120 "$B/too_many.cu" -o "$B/too_many" && card "$B/too_many" 2>/dev/null > out/too_many.txt; cat out/too_many.txt;;
dynamic) nvcc -arch=sm_120 dynamic.cu -o "$B/dynamic" && card "$B/dynamic" 2>/dev/null > out/dynamic.txt || exit 1;;
async) nvcc -arch=sm_120 -std=c++17 async.cu -o "$B/async" && three async card "$B/async" || exit 1;;
sass) nvcc -arch=sm_120 -cubin matmul_plain.cu -o "$B/p.cubin" && nvcc -arch=sm_120 -cubin matmul_tiled.cu -o "$B/t.cubin" && for k in p t; do echo "== $k"; cuobjdump -sass "$B/$k.cubin" | grep -oE '\b(LDS|LDG|STS|BAR|FFMA|IADD|LEA|IMAD|UIADD)[A-Z0-9._]*' | sort | uniq -c; done > out/sass.txt; for k in p t; do echo "== $k"; cuobjdump -sass "$B/$k.cubin" | python3 per_step.py; done > out/per_step.txt;;
listings) python3 -B check_listings.py "$B" "bash $KC/card_run.sh 0" > "$B/listings.txt"; r=$?; cp "$B/listings.txt" out/listings.txt; [ $r = 0 ] || exit 1;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch; print("torch", torch.__version__)'; date +%F; } > out/tools.txt;;
esac; done

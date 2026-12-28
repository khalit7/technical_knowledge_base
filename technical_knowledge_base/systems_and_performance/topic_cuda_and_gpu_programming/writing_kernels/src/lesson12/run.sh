#!/usr/bin/env bash
# Builds and runs everything lesson 12 shows; text output in out/. Programs are built outside the repository (BUILD). usage: run.sh [answers|times|counts|library|split|torch|all]
set -e; cd "$(dirname "$0")"; . ~/kb_data/cuda/env.sh; export CARD_NAME=${CARD_NAME:-cu-l12}; B=${BUILD:-~/kb_data/cuda/review_work/l12/build}; mkdir -p "$B" out; w=${1:-all}
build() { nvcc "$@" > "$B/build.log" 2>&1 || { cat "$B/build.log"; exit 1; }; }
# optional: ONLY="group group" picks single groups of times
three() { local o=$1; shift; : > "out/$o"; for k in 1 2 3; do echo "# start $k" >> "out/$o"; card "$@" >> "out/$o" 2>/dev/null; done; }
for f in softmax_first softmax sum layernorm library; do build -arch=sm_120 $f.cu -o "$B/$f"; done
build -std=c++17 -arch=sm_120 measure.cu -o "$B/measure"; build -std=c++17 -arch=sm_120 cub.cu -o "$B/cub"
build -arch=sm_120 --cudart=none -shared -Xcompiler -fPIC lib.cu -o "$B/lib12.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib"
case $w in answers|all) for f in softmax_first softmax sum; do three $f.txt "$B/$f"; done; build -arch=sm_120 sum_spread.cu -o "$B/sum_spread"; card "$B/sum_spread" > out/sum_spread.txt 2>/dev/null; card "$B/layernorm" > out/layernorm.txt 2>/dev/null; card python torch_compare.py "$B/lib12.so" values > out/values.txt 2>/dev/null;; esac
case $w in library|all) card "$B/library" > out/library.txt 2>/dev/null; three cub.txt "$B/cub";; esac
case $w in times|all) for g in ${ONLY:-sum own waves million split softmax small_softmax layernorm small_layernorm}; do three times_$g.txt "$B/measure" $g; done;; esac
case $w in torch|all) three torch.txt python torch_compare.py "$B/lib12.so" times;; esac
M=dram__bytes_op_read.sum,l1tex__m_l1tex2xbar_write_bytes_mem_lg_op_st.sum,l1tex__m_xbar2l1tex_read_bytes_mem_lg_op_ld.sum,l1tex__average_t_sectors_per_request_pipe_lsu_mem_global_op_ld.ratio,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum,smsp__inst_executed.sum,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_global_red.sum
case $w in counts|all) : > out/counts.txt; for g in sum own softmax layernorm small_softmax small_layernorm; do (cd "$B"; KIT_ONCE=1 prof --metrics $M ./measure $g 2>/dev/null) | python3 ../../../src/world/stages/count.py >> out/counts.txt; done;; esac
# section 4: both directions of door 2 (L2 cache to the SMs and back), the lines, device memory
S=dram__bytes_op_read.sum,dram__bytes_op_write.sum,l1tex__m_xbar2l1tex_read_bytes_mem_lg_op_ld.sum,l1tex__m_l1tex2xbar_write_bytes_mem_lg_op_st.sum,l1tex__average_t_sectors_per_request_pipe_lsu_mem_global_op_ld.ratio,l1tex__t_set_accesses_pipe_lsu_mem_global_op_ld.sum,l1tex__t_set_accesses_pipe_lsu_mem_global_op_st.sum,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_global_st.sum
case $w in split|counts|all) (cd "$B"; KIT_ONCE=1 prof --metrics $S ./measure split 2>/dev/null) | python3 ../../../src/world/stages/count.py > out/counts_split.txt;; esac

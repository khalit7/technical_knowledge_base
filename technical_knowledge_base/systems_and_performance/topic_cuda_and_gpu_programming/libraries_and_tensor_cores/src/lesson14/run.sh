#!/bin/bash
# Builds and runs the programs of lesson 14 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [library|page|ladder|two|rounds|counts|stalls|variants|clock|busy|first|types|sizes|batch|bias|own|listings|tools]   (nothing: all). Times: three program starts. Counts: one launch each, by the profiler ncu.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l14/build; mkdir -p "$B/links" "$H/out"; cd "$H"; what=${*:-library page ladder two rounds counts stalls variants clock busy first types sizes batch bias own listings tools}
ln -sf "$CUDA_HOME/lib/libcublas.so.13" "$B/links/libcublas.so"; export LD_LIBRARY_PATH=$CUDA_HOME/lib     # -lcublas must find the library of this toolkit, not an older one of the system
clean() { grep -vE '^USDT|^acquired|^released'; }
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done | clean > "$B/$o.txt"; [ "$(grep -c ^start "$B/$o.txt")" = 3 ] && cp "$B/$o.txt" "out/$o.txt" || exit 1; }
b() { nvcc -w -arch=sm_120 -std=c++17 "$1.cu" -L"$B/links" -lcublas -Xlinker -rpath="$CUDA_HOME/lib" -o "$B/$1" || exit 1; }
short() { grep -E '^  [a-z].*\(|smsp__|dram__|l1tex__|sm__cycles_active|rror' | sed -E 's/, Context.*//; s/\((T1|const)[^)]*\)//; s/ +/ /g'; }
for w in $what; do echo "== $w"; case $w in
library) b library; card "$B/library" 2>/dev/null > out/library.txt || exit 1; cat out/library.txt;;
page) nvcc -arch=sm_120 distance.cu -L"$B/links" -lcublas -o "$B/distance" && three page card "$B/distance";;
ladder) b ladder; three ladder card "$B/ladder";;
two) b ladder; three two card "$B/ladder" 2;;
rounds) b ladder; three rounds card "$B/ladder" rounds;;
counts) b ladder; (cd "$B" && ONCE=1 prof --print-units base --metrics dram__bytes_op_read.sum,l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed.sum,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_shared_ld.sum,sm__cycles_elapsed.max,smsp__issue_active.avg.pct_of_peak_sustained_active ./ladder 2>&1 | short) > "$B/counts.txt"; grep -q 'dram__.* [1-9]' "$B/counts.txt" && cp "$B/counts.txt" out/ || exit 1;;
stalls) b ladder; (cd "$B" && ONCE=1 prof --print-units base --metrics group:smsp__pcsamp_warp_stall_reasons ./ladder 2>&1 | short) > "$B/stalls.txt"; grep -q 'pcsamp.* [1-9]' "$B/stalls.txt" && cp "$B/stalls.txt" out/ || exit 1;;
variants) b variants; three variants card "$B/variants";;
clock) nvcc -w -arch=sm_120 -std=c++17 clock.cu -L"$B/links" -lcublas -l:libnvidia-ml.so.1 -Xlinker -rpath="$CUDA_HOME/lib" -o "$B/clock" && three clock card "$B/clock"; three clocktypes card python lib.py clock;;
busy) b ladder; (cd "$B" && ONCE=1 prof --print-units base --metrics sm__cycles_active.avg,sm__cycles_active.max,smsp__inst_executed_op_global_ld.sum,smsp__inst_executed_op_global_st.sum ./ladder rounds few 2>&1 | short) > "$B/busy.txt"; grep -q 'sm__.* [1-9]' "$B/busy.txt" && cp "$B/busy.txt" out/ || exit 1;;
first) b first; three first card "$B/first";;
types|sizes|batch) three $w card python lib.py $w;;
bias) three bias card python lib.py bias; export CUBLASLT_WORKSPACE_SIZE=16384; three bias16 card python lib.py bias; unset CUBLASLT_WORKSPACE_SIZE;;
own) nvcc -w -arch=sm_120 --cudart=none -shared -Xcompiler -fPIC own.cu -o "$B/libown.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib" || exit 1; three own card python own.py "$B/libown.so";;
listings) python3 -B check_listings.py "$B" "bash $KC/card_run.sh 0" > "$B/listings.txt"; r=$?; cp "$B/listings.txt" out/listings.txt; [ $r = 0 ] || exit 1;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch; print("torch", torch.__version__)'; echo "cuBLAS 13.4.3"; date +%F; } > out/tools.txt;;
esac; done

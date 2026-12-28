#!/bin/bash
# Runs the programs of lesson 19 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [search|auto|shares|again|log|layer|phases|modes|digits|often|small_first|tried|race|calls|hand|fused|grid|counters|place|bytes|files|limits|tools|listings (after build.sh of the page)]   (nothing: all but listings)
# The programs run as printed, in a folder outside the repository; the two folders in which torch.compile and Triton keep their work are there, too, and are emptied where a run says so.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l19/build/run; P="$H/../../../../topic_pytorch_ecosystem/src/model"; mkdir -p "$B" "$H/out"; cp -u "$H"/*.py "$H"/often.sh "$H"/tried.sh "$H"/by_hand.sh "$H"/files.sh "$P/model.py" "$P/data.txt" "$B"; cd "$B"
export TORCHINDUCTOR_CACHE_DIR=$B/kept TRITON_CACHE_DIR=$B/kept_triton
empty() { rm -rf "$B/kept" "$B/kept_triton"; }
clean() { grep -vE '^(USDT|acquired|released)|UserWarning: TRITON|warn_once\(FP_FUSION' | sed -E "s#$HOME/[^ ]*/##g; s#/[^ ]*/site-packages/##g"; }
go() { for t in $(seq 30); do timeout 110 bash $KC/card_run.sh 0 "$@" > "$B/one" 2>&1; r=$?; [ $r = 3 ] || [ $r = 4 ] || break; sleep 15; done; [ $r = 0 ] || { echo "FAILED ($r): $*"; tail -3 "$B/one"; }; clean < "$B/one"; }
three() { for s in 1 2 3; do echo "start $s"; "$@"; done; }
new() { empty; go "$@"; }
for w in ${*:-search auto shares log layer phases modes digits often small_first tried race calls hand fused grid counters place bytes files limits tools}; do echo "== $w"; case $w in
search) three go python search.py > "$H/out/search.txt";;
auto) three new python auto.py > "$H/out/auto.txt";;
shares) { new python shares.py; echo '== again'; go python shares.py; } > "$H/out/shares.txt";;
log) empty; TORCH_LOGS=+torch._inductor.runtime.triton_heuristics go python shares.py > "$H/out/log.txt"; f=$(find "$B/kept" -name '*.best_config'); cat $f > "$H/out/best_config.txt"; empty; TORCH_LOGS=kernel_code go python shares.py > "$H/out/kernel.txt";;
layer) three new python layer.py > "$H/out/layer.txt"; empty; TORCH_LOGS=kernel_code go python layer.py > "$H/out/layer_kernels.txt";;
phases) for k in shares gpt; do for s in 1 2 3; do go python phases.py $k "$B/ph" new; go python phases.py $k "$B/ph" again; done; done > "$H/out/phases.txt";;
modes) { for k in shares matmul; do for m in default max-autotune-no-cudagraphs; do three new python modes.py $k $m; done; done; three new python modes.py gpt default; } | cat | grep -v ^start > "$H/out/modes.txt";;
digits) { new python digits.py; for e in TRITON_DEFAULT_FP_FUSION=0 TORCHINDUCTOR_ENABLE_FP_FUSION=0; do echo "== $e"; empty; ( export $e; go python digits.py ); done; } > "$H/out/digits.txt";;
often) { for k in 1 2 3 4; do go bash often.sh 5 32 64; done; echo '== large first'; for k in 1 2; do go bash often.sh 5 1048576 2097152; done; } > "$H/out/often.txt";;
small_first) for s in 1 2 3 4 5 6; do echo "== new"; new python small_first.py 32 64; if grep -q ' 9[0-9][0-9] us' "$B/one"; then echo '== kept'; go python small_first.py 32 64; echo '== kept, large first'; go python small_first.py 1048576 2097152; echo '== emptied, large first'; new python small_first.py 1048576 2097152; break; fi; done > "$H/out/small_first.txt";;
tried) { go bash tried.sh 6 32 64; echo '== large'; go bash tried.sh 3 1048576 2097152; } 2>&1 | grep -E '^==|^start|^rows|XBLOCK.*nreg' | grep -v 'Best config' | sed -E 's/^.*\] (XBLOCK)/\1/' > "$H/out/tried.txt";;
race) TORCH_LOGS=autotuning new python modes.py matmul max-autotune-no-cudagraphs | grep -vE '^USDT' > "$H/out/race.txt";;
calls) { new python calls.py 32 32 64 64 4096 2097152; echo '== next start'; go python calls.py 32 32 64 64 4096 2097152; echo '== next start, large first'; go python calls.py 1048576 2097152; echo '== each size'; new python calls.py each 32 64 2097152; echo '== shares'; new python calls.py shares; } > "$H/out/calls.txt";;
hand) { new python small_first.py 32 64; go bash by_hand.sh 1 8 1; } > "$H/out/hand.txt";;
fused) { for s in 1 2 3; do new python modes.py gpt default; echo '== off'; ( export TORCHINDUCTOR_ENABLE_FP_FUSION=0; new python modes.py gpt default ); done; echo '== kept folder'; new python digits.py; for e in TORCHINDUCTOR_ENABLE_FP_FUSION=0 TRITON_FORCE_DISABLE_FP_FUSION=1; do echo "== $e"; ( export $e; go python digits.py ); done; echo '== TRITON_FORCE_DISABLE_FP_FUSION=1, empty folder'; ( export TRITON_FORCE_DISABLE_FP_FUSION=1; new python digits.py ); } > "$H/out/fused.txt";;
grid) { three go python grid.py; } > "$H/out/grid.txt";;
counters) { go $KC/perf/perfrun $KC/tools/nsight_compute/ncu --metrics sm__cycles_active.sum,sm__cycles_active.max,sm__ctas_launched.sum python "$B/grid.py" small | grep -A9 '^ *matmul' | grep -E 'matmul|sm__' | sed -E 's/ Context.*//; s/  +/ /g'; } > "$H/out/counters.txt";;
place) go python place.py > "$H/out/place.txt";;
bytes) for k in small large; do echo "== $k"; go $KC/perf/perfrun $KC/tools/nsight_compute/ncu --metrics l1tex__m_xbar2l1tex_read_bytes.sum,dram__bytes_op_read.sum python "$B/grid.py" $k | grep -A7 '^ *matmul' | grep -E 'matmul|l1tex__|dram__' | sed -E 's/ Context.*//; s/  +/ /g'; done > "$H/out/bytes.txt";;
files) { go bash files.sh 6; go bash files.sh 6; } > "$H/out/files.txt";;
limits) { echo '== one row'; new python calls.py 32 64 4096 1 64x128 128x32; echo '== each, 11 sizes'; new python calls.py each 32 64 96 128 160 192 224 256 288 320 352; echo '== copied folder'; new python calls.py 32 64; cp -r kept copied; cp -r kept copied2; cp -r kept_triton copied_triton; empty; echo '== other path'; ( export TORCHINDUCTOR_CACHE_DIR=$B/copied TRITON_CACHE_DIR=$B/copied_triton; go python calls.py 32 64 ); empty; mv copied2 kept; echo '== same path'; go python calls.py 32 64; rm -rf copied copied_triton; echo '== by hand'; new python small_first.py 32 64; go bash by_hand.sh 16 3; } 2>&1 | grep -E '^(rows|==|first|XBLOCK [0-9]|arange.s range)|recompile_limit' | sed -E 's/^W.*(torch._dynamo hit)/\1/' > "$H/out/limits.txt";;
tools) { nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch, triton; print("torch", torch.__version__, "triton", triton.__version__)'; date +%F; } > "$H/out/tools.txt";;
listings) empty; mkdir -p "$B/cut"; python3 -B "$H/check_listings.py" "$B/cut" 2>&1 | clean > "$H/out/listings.txt"; cat "$H/out/listings.txt";;
esac; done

#!/bin/bash
# Builds and runs stages of the CUDA course's world.   usage, from any folder:
#   bash stages/run.sh s08_matmul            build, run on card 0, keep the text in runs/s08_matmul.txt
#   bash stages/run.sh again s08_matmul      two more program starts: only their "time" lines, in runs/s08_matmul.again.txt
#   bash stages/run.sh count s08_matmul [metrics]   the profiler's counters for one launch of each kernel, in runs/s08_matmul.count.txt
#   bash stages/run.sh show s08_matmul       build and run, keep nothing (WHERE=card1 for card 1)
# Needs CARD_NAME (your name for the lock). Programs are built in ~/kb_data/cuda/world/build, never in the repository.
. ~/kb_data/cuda/env.sh; : "${CARD_NAME:?export CARD_NAME=cu-<your name>}"
W=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); B=~/kb_data/cuda/world/build; mkdir -p "$B"
how=keep; case $1 in again|count|show) how=$1; shift;; esac
name=$1; shift; src=; for f in "$W"/{stages,failures}/$name.{py,cu}; do [ -f "$f" ] && { src=$f; break; }; done; [ -n "$src" ] || { echo "no stage $name"; exit 2; }
first=$(sed -n 1p "$src"); flags=$(sed -n 's|^// build: ||p; s|^# build: ||p' "$src" | head -1); where=${WHERE:-$(sed -n 's|^// where: ||p; s|^# where: ||p' "$src" | head -1)}; where=${where:-card}
export CARD_MAX=${CARD_MAX:-$(sed -n 's|^// seconds: ||p' "$src" | head -1)}; CARD_MAX=${CARD_MAX:-90}
scrub() { sed -E "s#$W/##g; s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g; s#/[^ ]*/site-packages/##g"; }
if [ "${src##*.}" = cu ]; then
  nvcc -O3 -arch=sm_120 -std=c++17 ${flags//\$CUDA_HOME/$CUDA_HOME} "$src" -o "$B/$name" 2>&1 | scrub; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
  run=("$B/$name"); say="nvcc -O3 -arch=sm_120 -std=c++17${flags:+ $flags} $name.cu -o $name"
else run=(python "$src"); say="python $name.py"; fi
export WORLD=$W BUILD=$B
host() { "$@"; }
head_() { echo "$say"; echo "RTX 5090 ($where), $(date +%F), nvcc $(nvcc --version | sed -n 's/.*, V//p'), driver $(nvidia-smi -i 0 --query-gpu=driver_version --format=csv,noheader)"; echo; }
cd "$B"; O=$W/runs/$name
case $how in
  show)  "$where" "${run[@]}" "$@" 2>&1 | scrub;;
  keep)  "$where" "${run[@]}" "$@" > "$B/$name.out" 2> "$B/$name.err"; r=$?; [ $r = 3 ] || [ $r = 4 ] && { cat "$B/$name.err"; exit $r; }
         { head_; { cat "$B/$name.out"; grep -vE '^(acquired|released) |^USDT|FP_FUSION' "$B/$name.err"; [ $r = 0 ] || echo "(the program ended with exit code $r)"; } | scrub; } | tee "$O.txt";;
  again) { head_; for s in 2 3; do echo "start $s"; "$where" "${run[@]}" "$@" 2>/dev/null | grep '^time'; done; } | scrub | tee "$O.again.txt";;
  count) M=${1:-$(sed -nE 's/^(\/\/|#) counters: //p' "$src" | head -1)}; M=${M:-dram__bytes_op_read.sum,dram__bytes_op_write.sum,smsp__inst_executed.sum,smsp__thread_inst_executed_per_inst_executed.ratio,sm__cycles_elapsed.max}
         KIT_ONCE=1 prof --metrics "$M" "${run[@]}" > "$B/$name.count" 2>&1; r=$?; { echo "KIT_ONCE=1 ncu --metrics $M ./$name"; head_; python "$W/stages/count.py" < "$B/$name.count"; } | scrub | tee "$O.count.txt"; exit $r;;
esac

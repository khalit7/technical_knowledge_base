#!/bin/bash
# Builds and runs lesson 0's own programs on card 0 and keeps their text in out/ (compiled files stay outside the repository).
# usage, from any folder: export CARD_NAME=<your name for the lock>; bash run.sh [name ...]   (no name: all)
. ~/kb_data/cuda/env.sh; : "${CARD_NAME:?export CARD_NAME first}"
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); B=~/kb_data/cuda/review_work/l0/build; mkdir -p "$B" "$H/out"
scrub() { sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g" | grep -vE '^(acquired|released) |^USDT|FP_FUSION'; }
top() { echo "$1"; echo "RTX 5090 (card 0), $(date +%F), nvcc $(nvcc --version | sed -n 's/.*, V//p'), driver $(nvidia-smi -i 0 --query-gpu=driver_version --format=csv,noheader)"; echo; }
cu() { nvcc -O3 -arch=sm_120 -std=c++17 "$H/$1.cu" -o "$B/$1" || exit 1; }
all=${*:-squares steps workers one_core order launches big empty}
for n in $all; do
  case $n in
    squares) cu squares; { top "nvcc -O3 -arch=sm_120 squares.cu -o squares; ./squares <how many numbers>, three program starts each"; for k in 1000000 100000 10; do for s in 1 2 3; do card "$B/squares" $k; echo; done; done; };;
    steps|workers|order|empty) cu $n; { top "nvcc -O3 -arch=sm_120 -std=c++17 $n.cu -o $n; ./$n, three program starts"; for s in 1 2 3; do card "$B/$n"; echo; done; };;
    one_core) g++ -O3 -march=native -ffp-contract=fast "$H/one_core.cpp" -o "$B/one_core"; { echo "g++ -O3 -march=native -ffp-contract=fast one_core.cpp -o one_core; one core of an AMD Ryzen 9 9950X (16 cores), three program starts"; echo; for s in 1 2 3; do nice -n 15 "$B/one_core"; done; };;
    launches) { top "python launches.py, torch 2.16.0+cu132"; card python "$H/launches.py"; };;
    big) nvcc -O3 -arch=sm_120 -std=c++17 --cudart=none -shared -Xcompiler -fPIC "$H/ours.cu" -o "$B/libours.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib" || exit 1
      { top "python big.py libours.so, torch 2.16.0+cu132; ours.cu built with nvcc -O3 -arch=sm_120 --cudart=none -shared"; card python "$H/big.py" "$B/libours.so"; };;
  esac 2>&1 | scrub > "$H/out/$n.txt"; echo "== $n"; cat "$H/out/$n.txt"
done

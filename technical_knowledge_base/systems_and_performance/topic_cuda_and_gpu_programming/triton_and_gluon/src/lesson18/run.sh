#!/bin/bash
# Runs the programs of lesson 18 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [page|checks|look|times|loops|first|helion|wrap|launch|queue|advanced|configs|listings|tools]   (nothing: all). Times: three program starts.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); export BUILD=~/kb_data/cuda/review_work/l18/build; export TRITON_CACHE_DIR=$BUILD/tcache; mkdir -p "$BUILD" "$H/out"; cd "$H"; what=${*:-page checks look times loops first helion wrap launch queue advanced configs tools}
P="python -B -W ignore"; keep() { cp "$BUILD/$1.txt" "out/$1.txt"; }
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; "$@" 2>/dev/null || exit 1; done > "$BUILD/$o.txt" || exit 1; keep $o; }
lib() { nvcc -w -arch=sm_120 --cudart=none -shared -Xcompiler -fPIC $1.cu -o "$BUILD/$2.so" -L"$CUDA_HOME/lib" -l:libcudart.so.13 -Xlinker -rpath="$CUDA_HOME/lib" || exit 1; }
for w in $what; do case $w in
page) for f in square ten_numbers softmax matmul; do echo "== $f"; card $P $f.py 2>/dev/null || exit 1; done > "$BUILD/page.txt" || exit 1; keep page;;
checks) card $P checks.py > "$BUILD/checks.txt" 2>"$BUILD/checks.err" || { cat "$BUILD/checks.err"; exit 1; }; keep checks;;
look) card $P look.py > "$BUILD/look.txt" 2>"$BUILD/look.err" || { cat "$BUILD/look.err"; exit 1; }; keep look;;
times) lib cuda_lib libcuda18; three times card $P measure.py "$BUILD/libcuda18.so";;
loops) lib loops_lib libloops18; three loops card $P loops.py "$BUILD/libloops18.so";;
first) first() { c=$BUILD/cold$RANDOM; rm -rf "$BUILD"/cold*; card $P first.py $c; card $P first.py $c; rm -rf $c; }; three first first;;
helion) three helion card timeout 75 $P helion_softmax.py;;
configs) card $P configs.py > "$BUILD/configs.txt" 2>/dev/null || exit 1; keep configs;;
wrap) three wrap card $P wrap.py;;
launch) three launch card $P launch.py;;
queue) three queue card $P queue_or_idle.py;;
advanced) card $P advanced18.py > "$BUILD/advanced.txt" 2>/dev/null || exit 1; keep advanced;;
listings) python3 -B check_listings.py "$BUILD" "bash $KC/card_run.sh 0" > "$BUILD/listings.txt" 2>/dev/null; keep listings; tail -1 out/listings.txt;;
tools) { nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -W ignore -c 'import torch, triton; from importlib.metadata import version as v; print("torch", torch.__version__, "triton", triton.__version__, "helion", v("helion"))'; nvcc --version | sed -n 4p; date +%F; } > out/tools.txt;;
esac; done

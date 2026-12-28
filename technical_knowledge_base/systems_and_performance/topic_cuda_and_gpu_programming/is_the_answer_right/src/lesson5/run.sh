#!/bin/bash
# Builds and runs every program of lesson 5 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [small|race|digits|tools|price|same|printed]   (nothing: all). "printed" takes the listings from the built page, so build first. "same" also needs both cards for some seconds.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l5/build; mkdir -p "$B" "$H/out"; what=${1:-small race digits tools price same printed}
S=$KC/tools/cuda_sanitizer_api/compute-sanitizer/compute-sanitizer
scrub() { sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g; /^(acquired|released) /d"; }
b() { nvcc -O3 -lineinfo -arch=sm_120 "$@" || exit 1; }
# go <file> <card|card1|cards>: runs the commands from stdin, each headed "== command" and closed by its exit code
go() { while read -r c; do printf '%s\n' "echo '== $c'" "timeout 60 bash -c '$c' 2>&1" 'echo "exit code $?"'; done > "$B/$1.sh"; (cd "$B" && "$2" bash "$1.sh" 2>/dev/null) | scrub > "$B/$1.out"; [ "$(grep -c '^exit code' "$B/$1.out")" = "$(grep -c '^echo .==' "$B/$1.sh")" ] || { echo "$1: not complete (card busy?)"; exit 1; }; cp "$B/$1.out" "$H/out/$1.txt"; cat "$H/out/$1.txt"; }
cd "$H"
for w in $what; do case $w in
small) for f in past old_answer three sizes relu launches fma colleague gap whole huge; do b $f.cu -o "$B/$f"; done; nvcc -O3 -arch=sm_120 -fmad=false fma.cu -o "$B/fma_off"
  sed 's/n = 384;/n = 400;/' past.cu > "$B/past400.cu"; b "$B/past400.cu" -o "$B/past400"; cp relu.py emb.py "$B"
  printf '%s\n' ./past ./past400 ./old_answer ./three ./sizes ./relu "python relu.py" ./launches "CUDA_LAUNCH_BLOCKING=1 ./launches" ./fma ./fma_off ./colleague ./gap ./whole ./huge "python emb.py" | go small card
  { nvcc --version | sed -n 4p; python -c 'import torch; print("torch", torch.__version__)'; $S --version | sed -n 3p; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader -i 0; date +%F; } | scrub > out/versions.txt;;
printed) names=$(python3 "$H/printed.py" "$B") || exit 1; for f in $names; do b "$B/$f.cu" -o "$B/$f"; done; for f in $names; do echo "./$f"; done | go printed card1;;
race) b race.cu -o "$B/race"; for a in "0 256 0 20" "0 512 0 20" "0 1000000 0 20" "1 256 0 20" "1 256 0 1000" "1 256 1 20" "1 256 1 1000" "1 1000000 0 20" "2 256 1 1000" "2 1000000 1 20" "1 256 3 20" "1 512 3 20" "1 256 3 1000" "2 256 3 1000"; do echo "./race $a"; done | go race card;;
digits) b digits.cu -o "$B/digits"; cp reference.py "$B"
  { for a in "10 10000" "100 10000" "512 10000" "1000 10000" "10000 5000" "100000 1000" "1000000 200" "10000000 20"; do echo "./digits $a"; done; echo "python reference.py 1000 1000000"; } | go digits card1;;
tools) for f in past race unwritten launches; do b $f.cu -o "$B/$f"; done; b "$B/past400.cu" -o "$B/past400"; cp pool.py "$B"; b -fdevice-sanitize=memcheck past.cu -o "$B/past_built"
  b -shared -Xcompiler -fPIC --cudart=none pool.cu -o "$B/libpool.so" -L$CUDA_HOME/lib -l:libcudart.so.13
  T="compute-sanitizer --print-limit 1"
  { echo "$T ./past"; echo "$T --padding 64 ./past"; echo "$T ./past400"; echo "$T ./past_built"; echo "$T --padding 64 ./past_built"
    echo "$T python pool.py ./libpool.so"; echo "$T --padding 64 python pool.py ./libpool.so"; echo "PYTORCH_NO_CUDA_MEMORY_CACHING=1 $T python pool.py ./libpool.so"; echo "PYTORCH_NO_CUDA_MEMORY_CACHING=1 $T --padding 64 python pool.py ./libpool.so"
    for p in "past" "race 0 512 0 1" "race 1 256 0 1" "race 2 256 0 1" "race 1 256 2 1" "unwritten 0" "unwritten 1" "unwritten 3" "unwritten 4" "unwritten 5" "launches"; do for t in "--padding 64" "--tool racecheck" "--tool initcheck" "--tool synccheck"; do echo "$T $t ./$p"; done; done
    for k in 0 1 2 3 4 5; do echo "./unwritten $k"; done; echo "$T --tool racecheck ./race 1 256 0 20"; echo "$T --tool initcheck --initcheck-address-space shared ./race 1 256 0 1"; } > "$B/tools.list"
  ln -sf "$S" "$B/compute-sanitizer"; export PATH=$B:$PATH; head -20 "$B/tools.list" | go tools1 card1 > /dev/null; tail -n +21 "$B/tools.list" | go tools2 card1 > /dev/null; grep -hE '^==[^=]|SUMMARY' out/tools1.txt out/tools2.txt;;
price) b price.cu -o "$B/price"; ln -sf "$S" "$B/compute-sanitizer"; export PATH=$B:$PATH
  for s in 1 2 3; do printf '%s\n' ./price "compute-sanitizer ./price" "compute-sanitizer --padding 64 ./price" "compute-sanitizer --tool initcheck ./price" "compute-sanitizer --tool racecheck ./price" | go price$s card | grep square; done;;
same) cp same.py "$B/same.py"; for s in 1 2 3; do card python "$H/same.py" 2>/dev/null > "$B/same$s.txt" || exit 1; cp "$B/same$s.txt" out/; done; cards python "$H/same.py" two 2>/dev/null > "$B/two.txt" || exit 1; cp "$B/two.txt" out/two.txt; cat out/same1.txt out/two.txt;;
esac; done

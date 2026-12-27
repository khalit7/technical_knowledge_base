#!/bin/bash
# Builds and runs every program of lesson 1 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [small|blocks|times|late|adv]   (nothing: all five)
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l1/build; mkdir -p "$B" "$H/out"; what=${1:-small blocks times late adv}
scrub() { sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g; s#^bash: line 1: +[0-9]+ (Segmentation fault +\(core dumped\)).*#\1#"; }
b() { nvcc -arch=sm_120 "$1" -o "$B/$2" || exit 1; }
cd "$H"
for w in $what; do case $w in
small)
  for f in square square_checked addresses errors; do b $f.cu $f; done
  nvcc square.cu -o "$B/square_no_arch" 2>&1 | tee "$B/warn.txt"; nvcc square_checked.cu -o "$B/checked_no_arch" 2>&1 | tee -a "$B/warn.txt"; nvcc -arch=native square.cu -o "$B/square_native"; nvcc errors.cu -o "$B/errors_no_arch"
  # variants of one line each: the processor opens an address of the card; 3 thread blocks; x instead of cx
  awk '{print} /HostToDevice/ {print "  printf(\"%g\\n\", cx[5]);"}' square.cu > "$B/open_card.cu"; b "$B/open_card.cu" open_card
  sed 's/<<<4, 256>>>/<<<3, 256>>>/' square.cu > "$B/three.cu"; b "$B/three.cu" three
  sed 's/>>>(cx, cy, n)/>>>(x, cy, n)/' square_checked.cu > "$B/wrong_x.cu"; b "$B/wrong_x.cu" wrong_x
  for v in open_card three wrong_x; do echo "== $v"; s=square; [ $v = wrong_x ] && s=square_checked; diff $s.cu "$B/$v.cu" | grep '^[<>]'; done > out/variants.txt
  { for c in ./square_no_arch ./square ./checked_no_arch ./square_checked ./square_native ./three ./wrong_x ./open_card "./errors 1" "./errors 2" "./errors 3" "./errors_no_arch 3"; do echo "echo '== ${c/$H\//}'; bash -c '$c; exit \$?' 2>&1; echo \"exit code \$?\""; done; } > "$B/small.sh"
  (cd "$B" && card bash small.sh 2>/dev/null) | scrub > out/small.txt || exit 1
  { echo "words of nvcc without -arch: $(wc -w < "$B/warn.txt")"; for f in square_no_arch square; do echo "inside $f:"; cuobjdump -lelf -lptx "$B/$f" | sed -E 's/^(ELF|PTX) file +[0-9]+: +/  /'; done
    nvcc --version | sed -n 4p; g++ --version | head -1; nvidia-smi | sed -n 3p; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader -i 0; nvidia-smi -q -i 0 | grep Addressing; date +%F; } | scrub > out/tools.txt; cat out/small.txt out/tools.txt
  # addresses change with every start and the page explains these, so they are kept: delete the files to make new ones (and change the text of section 2)
  [ -f out/addresses.txt ] || card "$B/addresses" 2>/dev/null > out/addresses.txt; [ -f out/pointer.txt ] || card python "$H/pointer.py" 2>/dev/null > out/pointer.txt;;
blocks) b blocks.cu blocks; card "$B/blocks" 2>/dev/null > out/blocks.txt || exit 1; wc -l out/blocks.txt;;
times) b times.cu times; for s in 1 2 3; do echo "start $s"; card "$B/times" 2>/dev/null || exit 1; done > "$B/times.txt" && cp "$B/times.txt" out/times.txt; cat out/times.txt;;
late) b late.cu late; nvcc late.cu -o "$B/late_no_arch"; for c in "late 0" "late 0" "late 0" "late 1" "late 2" "late_no_arch 2" "late 3" "late 3" "late 3" "late 4" "late 5" "late 5" "late 5"; do echo "echo '== $c'; $B/$c"; done > "$B/late.sh"; card bash "$B/late.sh" 2>/dev/null > out/late.txt || exit 1; cat out/late.txt;;
adv) b adv.cu adv; { echo "$B/adv"; for o in 1048576 2097152 16777216 268435456 17179869184; do echo "$B/adv 0 $o"; echo "$B/adv 1 $o"; done; echo "$B/adv 2 0"; echo "echo with CUDA_LAUNCH_BLOCKING=1"; echo "CUDA_LAUNCH_BLOCKING=1 $B/adv 1 17179869184"; } > "$B/adv.sh"; card bash "$B/adv.sh" 2>/dev/null | scrub > out/adv.txt; cat out/adv.txt;;
esac; done

#!/bin/bash
# Builds and runs every program of lesson 2 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [small|big|times]   (nothing: all three)
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l2/build; mkdir -p "$B" "$H/out"; what=${1:-small big times}; cd "$H"
scrub() { sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g"; }
b() { nvcc -O3 -arch=sm_120 -std=c++17 -I"$H" "$1" -o "$B/$2" || exit 1; }
v() { sed "$2" bias.cu > "$B/$1.cu"; cmp -s bias.cu "$B/$1.cu" && { echo "variant $1 changes nothing"; exit 1; }; b "$B/$1.cu" $1; }
for w in $what; do case $w in
small)
  for f in who last grid; do b $f.cu $f; done; nvcc -arch=sm_120 bias.cu -o "$B/bias" || exit 1
  # the same program that also writes a map of the wrong places (1 per wrong number) to a second channel, for the figure of the opening
  v map 's|^  printf("%d rows x|  if (cols == 43) for (int r = 0; r < rows; r++) { for (int c = 0; c < cols; c++) fputc(y[r * cols + c] != x[r * cols + c] + bias[c] ? 49 : 48, stderr); fputc(10, stderr); }\n&|'
  v right 's|  if (i < rows \* cols) y|  if (row < rows \&\& col < cols) y|'
  v wide 's|test(64, 43)|test(64, 48)|'
  v swapped 's|blocks((cols + 15) / 16, (rows + 15) / 16)|blocks((rows + 15) / 16, (cols + 15) / 16)|; s|  if (i < rows \* cols) y|  if (row < rows \&\& col < cols) y|'
  for f in map right wide swapped; do echo "== $f"; diff bias.cu "$B/$f.cu" | grep '^[<>]'; done > out/variants.txt
  cat > "$B/small.sh" <<X
cd $B; for k in 1 2 3 4 5; do echo "== bias, start \$k"; ./bias; done; echo '== map'; ./map 2> map.txt; for f in right wide swapped; do echo "== \$f"; ./\$f; done; echo '== who'; ./who; for k in 1 2 3 4 5 6 7 8 9 10; do echo "== small table, start \$k"; ./who | grep '^one test'; done; echo '== last'; ./last
X
  card bash "$B/small.sh" 2>/dev/null | scrub > out/small.txt || exit 1; cp "$B/map.txt" out/map.txt; card "$B/grid" 2>/dev/null > out/grid.txt; card python torch_check.py 2>/dev/null > out/torch.txt
  b near.cu near; card "$B/near" 2>/dev/null > out/near.txt || exit 1
  { nvcc --version | sed -n 4p; g++ --version | head -1; nvidia-smi | sed -n 3p; nvidia-smi --query-gpu=name --format=csv,noheader -i 0; date +%F; } | scrub > out/tools.txt; cat out/small.txt out/torch.txt out/tools.txt;;
big) b big.cu big; for w in limits note int long second mixed int_n; do echo "== $w"; card "$B/big" $w 2>/dev/null; done | scrub > "$B/big.txt"; cp "$B/big.txt" out/big.txt; cat out/big.txt;;
times) b split.cu split; for s in 1 2 3; do echo "start $s"; card "$B/split" 2>/dev/null || exit 1; done > "$B/times.txt" && cp "$B/times.txt" out/times.txt; cat out/times.txt;;
esac; done

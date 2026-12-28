#!/bin/bash
# Builds and runs every program of lesson 4 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [puzzle|probe|order|splits|marks|counts|listings|hang|times|times2|torch|adv|check|tools]   (nothing: all)
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l4/build; mkdir -p "$B" "$H/out"; what=${1:-puzzle probe order splits marks counts hang times times2 torch adv check tools}
b() { nvcc -arch=sm_120 "$1" -o "$B/$2" || exit 1; }
cd "$H"
for w in $what; do case $w in
puzzle)   # five starts of the program each; the atomic one differs from mean_race.cu in one line
  b mean_race.cu mean_race; b mean_right.cu mean_right
  sed -e 's|^// WRONG.*|// every addition is atomic|' -e 's|sum\[0\] += loss\[i\];|atomicAdd(\&sum[0], loss[i]);|' mean_race.cu > "$B/mean_atomic.cu"; b "$B/mean_atomic.cu" mean_atomic; diff mean_race.cu "$B/mean_atomic.cu" | grep '^[<>]' > out/atomic_diff.txt
  for p in race atomic right; do echo "echo '== mean_$p'; for i in 1 2 3 4 5; do $B/mean_$p; done"; done > "$B/p.sh"; card bash "$B/p.sh" 2>/dev/null > out/puzzle.txt || exit 1; cat out/puzzle.txt;;
probe) b probe.cu probe; for k in 3 4 5 6 7; do echo "echo '== $k'; $B/probe $k"; done > "$B/q.sh"; card bash "$B/q.sh" 2>/dev/null > out/probe.txt || exit 1; cat out/probe.txt;;
order) b order.cu order; card timeout 10 "$B/order" 2>/dev/null > out/order.txt; cat out/order.txt;;
splits)   # each start is ended by timeout
  nvcc -O3 -std=c++17 -arch=sm_120 splits.cu -o "$B/splits" || exit 1; for a in "neighbours 1" "warps 4096" "halves 4096" later finished race; do echo "echo '== $a'; timeout 5 $B/splits $a; echo; echo exit code \$?"; done > "$B/s.sh"; sed -i 's/; echo; echo exit code \$?/; e=$?; echo; echo exit code $e/' "$B/s.sh"; card bash "$B/s.sh" 2>/dev/null > out/splits.txt; cat out/splits.txt;;
marks)    # who has reached which barrier, read while the card hangs
  nvcc -O3 -std=c++17 -arch=sm_120 marks.cu -o "$B/marks" || exit 1; for a in neighbours neighbours neighbours warps halves later later later light light light inside turn; do echo "echo \"$a: \$(timeout 4 $B/marks $a)\""; done > "$B/m.sh"; card bash "$B/m.sh" 2>/dev/null > out/marks.txt; cat out/marks.txt
  cuobjdump -sass "$B/marks" | awk '/Function : /{print} /BAR.SYNC|WARPSYNC|BRA/' | grep -oE 'Function.*|(@!?P[0-9] )?(BAR|WARPSYNC|BRA)[A-Z0-9._]*[^;]*' > out/marks_sass.txt
  b hang.cu hang; { echo 'the kernels of the page (hang.cu)'; cuobjdump -sass "$B/hang" | grep -oE 'Function.*|(BAR.SYNC|WARPSYNC)[A-Z0-9._]*'; } >> out/marks_sass.txt;;
listings) python3 check_listings.py "$B" || exit 1; card bash "$B/l.sh" 2>/dev/null > out/listings.txt; cat out/listings.txt;;
counts)   # warp instructions of the two sums inside a thread block, 4,096 blocks
  nvcc -O3 -std=c++17 -arch=sm_120 times2.cu -o "$B/times2" || exit 1; for w in halving one; do echo "== $w"; (cd "$B" && prof --metrics smsp__inst_executed.sum,smsp__inst_executed_shared_loads.sum,smsp__inst_executed_shared_stores.sum,smsp__cycles_active.avg ./times2 $w 2>&1 | grep 'smsp__' | sed 's/^ *//'); done > out/counts.txt; cat out/counts.txt;;
times2) nvcc -O3 -std=c++17 -arch=sm_120 times2.cu -o "$B/times2" || exit 1; for s in 1 2 3; do echo "start $s"; card "$B/times2" 2>/dev/null || exit 1; done > "$B/times2.txt" && cp "$B/times2.txt" out/times2.txt; cat out/times2.txt;;
hang)     # each start is ended by timeout after 5 seconds
  b hang.cu hang; for a in "arms 1" "arms 4096" "cured 4096" "quarter 4096" "fourth 4096" "chain 1020" "chain 1021"; do n=1; case $a in quarter*|fourth*) n=5;; esac; echo "echo '== $a'; for i in \$(seq $n); do timeout 5 $B/hang $a; echo exit code \$?; done"; done > "$B/h.sh"; card bash "$B/h.sh" 2>/dev/null > out/hang.txt; cat out/hang.txt;;
times) nvcc -O3 -std=c++17 -arch=sm_120 times.cu -o "$B/times" || exit 1; for s in 1 2 3; do echo "start $s"; card "$B/times" 2>/dev/null || exit 1; done > "$B/times.txt" && cp "$B/times.txt" out/times.txt; cat out/times.txt;;
torch) for s in 1 2 3; do echo "start $s"; card python torch_sum.py 2>/dev/null || exit 1; done > "$B/torch.txt" && cp "$B/torch.txt" out/torch.txt; card python torch_index.py 2>/dev/null > out/torch_index.txt; cat out/torch.txt out/torch_index.txt;;
adv) nvcc -O3 -std=c++17 -arch=sm_120 adv.cu -o "$B/adv" || exit 1; for s in 1 2 3; do echo "start $s"; card "$B/adv" 2>/dev/null || exit 1; done > "$B/adv.txt" && cp "$B/adv.txt" out/adv.txt; cat out/adv.txt;;
check)    # NVIDIA's checker for barriers on the program that never ends, with 1 thread block and a time limit
  b hang.cu hang; CARD_MAX=40 memcheck --tool synccheck "$B/hang" arms 1 2>&1 | grep -vE '^(acquired|released) ' | sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g" | head -40 > out/synccheck.txt; cat out/synccheck.txt;;
tools) b probe.cu probe; { echo "reads (LDS), writes (STS) of shared memory and barriers (BAR) in the machine code of the kernels, in order:"; cuobjdump -sass "$B/probe" | awk '/Function : /{print} /LDS|STS|BAR/' | grep -oE 'Function.*|(LDS|STS|BAR)[A-Z0-9._]*' | awk '/Function/{printf "%s%s:", n?"\n":"", $3; n=1; next} {printf " %s", $1} END{print ""}'; nvcc --version | sed -n 4p; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader -i 0; date +%F; } > out/tools.txt; cat out/tools.txt;;
esac; done

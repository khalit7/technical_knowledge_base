#!/bin/bash
# Builds and runs the programs of lesson 3 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [puzzle|relu|loops|cures|long|grid|short|sort|counts|present|turn|sass|tools]   (nothing: all). Times: three program starts, one after the other in the file. counts: one launch each, by the profiler.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l3/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-puzzle relu loops cures long grid short sort counts present turn sass tools}
nvcc -arch=sm_120 puzzle.cu -o "$B/puzzle" && nvcc -arch=sm_120 -std=c++17 cases.cu -o "$B/cases" || exit 1
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; card "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; cat "out/$o.txt"; }
for w in $what; do case $w in
puzzle) three puzzle "$B/puzzle";;
relu|loops|cures|long|grid) three $w "$B/cases" $w;;
short) card "$B/cases" short 2>/dev/null > out/short.txt || exit 1;;       # only its answers are used, no times
present) (cd "$B" && prof --metrics smsp__thread_inst_executed_per_inst_executed.ratio,smsp__thread_inst_executed_pred_on_per_inst_executed.ratio ./cases relu once 2>&1 | grep 'relu_\|copy(\|ratio' | sed 's/^ *//'
   prof --metrics smsp__warps_active.sum,smsp__cycles_active.sum ./cases loops once 2>&1 | grep 'own_length(\|active' | sed 's/^ *//') > out/present.txt; cat out/present.txt;;
sort) three sort python "$H/sort.py";;
counts) for g in ${G:-bill relu loops cures short grid}; do (cd "$B" && prof --metrics smsp__inst_executed.sum,smsp__thread_inst_executed.sum,smsp__thread_inst_executed_per_inst_executed.ratio ./cases $g once > $g.count 2>&1) || { tail -3 "$B/$g.count"; exit 1; }; python counts.py < "$B/$g.count" > out/$g.count.txt; cat out/$g.count.txt; done;;
turn) sed 's/int same = 1; same <= 128; same = same \* 2/int same = 48; same <= 48; same = same * 2/' puzzle.cu > "$B/turn.cu"; grep -q 'same = 48' "$B/turn.cu" && nvcc -arch=sm_120 "$B/turn.cu" -o "$B/turn" && three turn "$B/turn"
   (cd "$B" && prof --metrics smsp__inst_executed.sum ./turn 2>&1 | grep 'smsp__inst_executed.sum' | head -1 | tee "$H/out/turn.count.txt");;
sass) cuobjdump -sass "$B/cases" | awk '/Function : /{p=/_relu|relu_|copyP|short_armsILi2E|short_armsILi8E/} p' | grep -o 'Function : .*\|^ *\(/\*[0-9a-f]*\*/\)* *@\?[A-Z!][^;]*;' | sed 's#/\*[0-9a-f]*\*/##; s/^ */  /; s/ *;$//' | awk '!(/NOP/ && prev ~ /NOP|BRA/) {print} {prev = $0}' > out/relu.sass.txt; wc -l out/relu.sass.txt;;
tools) { nvcc --version | sed -n 4p; g++ --version | head -1; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; "$KC/tools/nsight_compute/ncu" --version 2>/dev/null | tail -1; date +%F; } > out/tools.txt; cat out/tools.txt;;
esac; done

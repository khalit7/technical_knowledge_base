#!/bin/bash
# Builds and runs the programs of lesson 11 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [lines|place|flags|which|ptx|text|steps|divide|stepscode|checker|times|combined|counts|code|tools]   (nothing: all). Times: three program starts, one after the other in the file. counts: one launch each, by the profiler.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l11/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-lines place flags which ptx text steps divide stepscode checker times combined counts code tools}
three() { o=$1; shift; for s in 1 2 3; do echo "start $s"; card "$@" 2>/dev/null || return 1; done > "$B/$o.txt" && cp "$B/$o.txt" "out/$o.txt" && cat "out/$o.txt"; }
sass() { cuobjdump -sass "$1" | grep -o 'Function : .*\|^ *\(/\*[0-9a-f]*\*/\)* *@\?!\?[A-Z][^;]*;' | sed 's# *;$##; s#^ */\*\([0-9a-f]*\)\*/ *#\1  #'; }
for f in two_lines same_place flags square_checked; do nvcc -arch=sm_120 $f.cu -o "$B/$f" || exit 1; done
nvcc -arch=sm_120 -use_fast_math flags.cu -o "$B/flags_fast"; nvcc -arch=sm_120 -fmad=false flags.cu -o "$B/flags_nofmad"
nvcc -std=c++17 -arch=sm_120 times.cu -o "$B/times"; nvcc -std=c++17 -arch=sm_120 -use_fast_math times.cu -o "$B/times_fast"
nvcc -std=c++17 -arch=sm_120 combined.cu -o "$B/combined"; nvcc square_checked.cu -o "$B/b_default"; nvcc -gencode arch=compute_90,code=sm_90 square_checked.cu -o "$B/b_90"; nvcc -gencode arch=compute_120,code=compute_120 square_checked.cu -o "$B/b_ptx"; cp "$B/square_checked" "$B/b_120"
nvcc -gencode arch=compute_90,code=sm_90 -gencode arch=compute_120,code=sm_120 -gencode arch=compute_120,code=compute_120 square_checked.cu -o "$B/b_two"; nvcc -arch=sm_120 divide_error.cu -o "$B/de"; nvcc -arch=sm_120 -use_fast_math divide_error.cu -o "$B/de_fast"
nvcc -arch=sm_120 ptx_text.cu -o "$B/ptx_text" -lcuda || exit 1
for w in $what; do case $w in
lines) three two_lines "$B/two_lines";;
place) card "$B/same_place" 2>/dev/null > out/same_place.txt; cat out/same_place.txt;;
flags) printf 'for f in flags flags_fast flags_nofmad; do echo "== $f"; %s/$f; done\n' "$B" > "$B/f.sh"; card bash "$B/f.sh" 2>/dev/null > out/flags.txt; cat out/flags.txt;;
which) printf 'cd %s; for f in b_default b_90 b_120 b_ptx b_two; do echo "== $f"; ./$f; done; echo "== b_120, CUDA_FORCE_PTX_JIT=1"; CUDA_FORCE_PTX_JIT=1 ./b_120\n' "$B" > "$B/w.sh"; { for f in b_default b_90 b_120 b_ptx b_two; do echo "inside $f: $( (cd "$B"; cuobjdump --list-elf $f; cuobjdump --list-ptx $f) 2>/dev/null | sed 's/.*: *//' | tr '\n' ' ')"; done; card bash "$B/w.sh" 2>/dev/null; } > out/which.txt; cat out/which.txt;;
ptx) nvcc -arch=sm_120 -ptx square_checked.cu -o "$B/p92.ptx"; sed 's/^\.version 9\.2/.version 9.1/' "$B/p92.ptx" > "$B/p91.ptx"; rm -rf "$B/cache"      # a store of its own, not the user's
   printf 'cd %s; export CUDA_CACHE_PATH=%s/cache; ./ptx_text p92.ptx "version 9.2"; for k in 1 2 3; do rm -rf cache; ./ptx_text p91.ptx "version 9.1, empty store $k"; ./ptx_text p91.ptx "version 9.1, again $k"; done\n' "$B" "$B" > "$B/p.sh"; card bash "$B/p.sh" 2>/dev/null | tee out/ptx_text.txt;;
text) rm -rf "$B/cache"; CUDA_CACHE_PATH="$B/cache" card python in_text.py 2>/dev/null | tee out/in_text.txt;;
steps) printf 'rm -rf %s/cache; CUDA_CACHE_PATH=%s/cache python %s/in_text_steps.py\n' "$B" "$B" "$H" > "$B/s.sh"; three in_text_steps bash "$B/s.sh";;      # an empty store at each start, so that a new text is really compiled
divide) printf 'echo "as always | $(%s/de)"; echo "-use_fast_math | $(%s/de_fast)"\n' "$B" "$B" > "$B/d.sh"; card bash "$B/d.sh" 2>/dev/null | tee out/divide_error.txt;;
stepscode) (cd "$B"; card python "$H/steps_code.py" 2>/dev/null; for k in input "in the text"; do cuobjdump -sass "$k.cubin" | grep -o '\*/ *@\?!\?[A-Z][^;]*;' | sed 's#^\*/ *##' > "$k.txt"; echo "$k: $(grep -c FFMA "$k.txt") FFMA, $(grep -c '^@\?!\?[UP0-9]* *BRA' "$k.txt") jumps (the last one is the jump to itself behind the end)"; done) | tee out/steps_code.txt; { echo "== input"; grep -v NOP "$B/input.txt"; } >> out/steps_code.txt;;
checker) (cd "$B"; memcheck --tool memcheck ./same_place 2>&1 | grep -v bench) | tee out/same_place_checker.txt;;
times) three times "$B/times"; three times_fast "$B/times_fast";;
combined) three combined "$B/combined";;
counts) M=smsp__inst_executed.sum,smsp__inst_executed_pipe_fp64.sum,smsp__inst_executed_op_global_st.sum,smsp__inst_executed_op_global_ld.sum,dram__bytes_op_write.sum
   (cd "$B"; for p in "one two_lines" "two two_lines" "square square_checked"; do set -- $p; echo "== $1"; prof --kernel-name $1 -c 1 --metrics $M ./$2 2>&1 | grep -E '__'; done
   for p in times times_fast combined; do echo "== $p"; KIT_ONCE=1 prof --metrics $M ./$p 2>&1 | grep -E '^ *[a-z_]+\(|__'; done) | sed 's/^ *//' > "$B/counts.txt"; cp "$B/counts.txt" out/counts.txt; cat out/counts.txt;;
code) nvcc -arch=sm_120 -Xptxas --warn-on-double-precision-use two_lines.cu -o "$B/warn" 2>&1 | grep -c 'double precision computations' > out/warnings.txt; for p in two_lines same_place square_checked flags flags_fast times times_fast; do sass "$B/$p" > out/$p.sass.txt; done; nvcc -arch=sm_120 -ptx square_checked.cu -o - | sed -n '/^\.version/,$p' > out/square_checked.ptx; nvcc -arch=sm_120 -ptx two_lines.cu -o - | sed -n '/^\.version/,$p' > out/two_lines.ptx
   nvcc -arch=sm_120 -Xptxas -O0 square_checked.cu -o "$B/square_O0"; sass "$B/square_O0" > out/square_O0.sass.txt; wc -l out/*.sass.txt out/*.ptx;;
tools) { nvcc --version | sed -n 4p; g++ --version | head -1; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; nvidia-smi | grep -o 'CUDA[^|]*Version: [0-9.]*'; date +%F; } > out/tools.txt; cat out/tools.txt;;
esac; done

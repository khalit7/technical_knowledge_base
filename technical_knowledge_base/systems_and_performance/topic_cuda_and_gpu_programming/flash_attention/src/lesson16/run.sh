#!/bin/bash
# lesson 16: builds and runs everything that the page shows; the output goes to out/.  usage: bash run.sh [build|page|cpu|watch|measure|bytes|waits|rounded|facts|heads|reasons|memory|listings]   (without a word: all)
# needs env.sh of the course (nv, card, prof, memcheck) and CARD_NAME; B: a folder outside the repository for programs
cd "$(dirname "$0")" || exit 1; . ~/kb_data/cuda/env.sh; B=${B:-~/kb_data/cuda/review_work/l16/build}; mkdir -p $B out; do_() { [ -z "$W" ] || [ "$W" = "$1" ]; }; W=$1
clean() { sed -e "s#$HOME#~#g" | grep -v 'acquired\|released'; }; three() { for i in 1 2 3; do echo "start $i"; "$@"; done; }
L="-Xcompiler -fPIC -shared --cudart=none -L$CUDA_HOME/lib -l:libcudart.so.13"; BL="-L$CUDA_HOME/lib -l:libcublas.so.13 -Xlinker -rpath=$CUDA_HOME/lib"
if do_ build; then python3 make_kernels.py $B && { for f in flash "plain $BL"; do set -- $f; echo "== $1.cu"; nv $1.cu ${@:2} -o $B/$1 -Xptxas -v; done; nv $B/watch.cu -o $B/watch; echo "== kernels.cu"; nv $B/kernels.cu -o $B/kernels.so $L -Xptxas -v; for T in 64 1024 4096; do nv -w $B/plain_$T.cu -o $B/plain_$T.so $L $BL; done; } 2>&1 | grep '==\|entry\|Used\|spill\|rror' | clean > out/build.txt; fi
if do_ page; then { three card $B/flash; three card $B/plain; three card python puzzle.py; } 2>&1 | clean > out/page.txt; fi
if do_ cpu; then python online.py > out/cpu.txt; fi
if do_ watch; then card $B/watch 2>&1 | clean > out/watch.txt; fi
if do_ measure; then three card python measure.py $B 2>&1 | clean > out/measure.txt; fi
if do_ rounded; then card python rounded.py $B 2>&1 | clean > out/rounded.txt; fi
if do_ bytes; then for k in plain flash efficient; do prof --kernel-name 'regex:flash|softmax|hide|Kernel2|fmha|where' --metrics dram__bytes_op_read.sum,dram__bytes_op_write.sum,l1tex__m_xbar2l1tex_read_bytes.sum,smsp__inst_executed.sum python measure.py $B once $k; done 2>&1 | clean | grep '^  [a-zA-Z]\|bytes\|inst' | cut -c1-230 > out/bytes.txt; fi
if do_ waits; then S=smsp__pcsamp_warps_issue_stalled; prof --kernel-name 'regex:flash' --metrics sm__cycles_active.avg,sm__cycles_elapsed.avg,smsp__pcsamp_sample_count,${S}_short_scoreboard,${S}_mio_throttle,${S}_math_pipe_throttle,${S}_long_scoreboard,smsp__inst_executed.sum python measure.py $B once flash 2>&1 | clean | grep '^  [a-zA-Z]\|cycles\|pcsamp\|inst' | cut -c1-230 > out/waits.txt; fi
if do_ reasons; then rm -f $B/why.ncu-rep; prof -o $B/why.ncu-rep --kernel-name 'regex:^flash' --metrics smsp__pcsamp_warps_issue_stalled_short_scoreboard python measure.py $B once flash > /dev/null 2>&1; python waited_for.py $B/why.ncu-rep ~/kb_data/cuda/tools/nsight_compute/extras/python 2>&1 | clean > out/reasons.txt; fi
if do_ heads; then card python heads.py $B 2>&1 | clean > out/heads.txt; fi
if do_ facts; then card python facts.py 2>&1 | clean | grep -v USDT > out/facts.txt; fi
if do_ memory; then sed 's/places = 4096/places = 256/' flash.cu > $B/small.cu; nv $B/small.cu -o $B/small && memcheck --padding 4096 $B/small 2>&1 | clean > out/memory.txt; fi
if do_ listings; then python3 check_listings.py $B > out/listings.txt; cat out/listings.txt; fi

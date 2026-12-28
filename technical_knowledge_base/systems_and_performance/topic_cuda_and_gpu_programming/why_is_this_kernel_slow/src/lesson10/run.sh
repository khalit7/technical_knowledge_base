#!/bin/bash
# Builds and runs the programs of lesson 10 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [three|refused|first|count|lines|report|sort|barrier|sizes|steps|busy|gaps|trace|tools]   (nothing: all). Times: three program starts, one after the other in the file.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l10/build; mkdir -p "$B" "$H/out"; cd "$H"; what=${*:-three refused first count lines report sort barrier sizes steps busy gaps trace kernsum extra extracount pieces loops clock loopcount tools}
python3 -c "s=open('three.cu').read(); open('$B/three_kernels.h','w').write(s[:s.index('// launch number')])"      # the kernels alone, for cases.cu
nvcc -arch=sm_120 -lineinfo three.cu -o "$B/three" && nvcc -arch=sm_120 -std=c++17 -I"$B" cases.cu -o "$B/cases" && nvcc -arch=sm_120 -I"$B" extra.cu -o "$B/extra" && nvcc -arch=sm_120 -std=c++17 -I"$B" loops.cu -o "$B/loops" && nvcc -arch=sm_120 gaps.cu -o "$B/gaps" || exit 1
scrub() { grep -vE '^(acquired|released) |^==PROF==|127\.0\.0\.1' | sed -E "s#$HOME/[^ ]*/##g; s#$(hostname)#computer#g; s/ +$//"; }
starts() { o=$1; shift; for s in 1 2 3; do echo "start $s"; card "$@" 2>/dev/null || exit 1; done > "$B/$o.txt" || exit 1; cp "$B/$o.txt" "out/$o.txt"; }
ncu_() { o=$1; shift; (cd "$B" && prof "$@" "./${PROG:-three}" once) > "$B/$o.txt" 2>&1 || { cat "$B/$o.txt" | tail -3; exit 1; }; scrub < "$B/$o.txt" > "out/$o.txt"; }
M=dram__bytes_op_read.sum,dram__bytes_op_write.sum,dram__throughput.avg.pct_of_peak_sustained_elapsed,smsp__thread_inst_executed_per_inst_executed.ratio,smsp__inst_executed.sum,smsp__issue_active.avg.pct_of_peak_sustained_active,sm__warps_active.avg.per_cycle_active,sm__cycles_elapsed.max,smsp__pcsamp_interval_cycles
S="--section SpeedOfLight --section ComputeWorkloadAnalysis --section MemoryWorkloadAnalysis --section Occupancy --section SchedulerStats --section WarpStateStats --section LaunchStats --section InstructionStats"
for w in $what; do case $w in
three) starts three "$B/three";;
first) ncu_ first --metrics dram__bytes_op_read.sum;;
count) ncu_ count --print-units base --metrics group:smsp__pcsamp_warp_stall_reasons,$M;;
lines) ncu_ lines --csv --kernel-name b_slow --metrics smsp__pcsamp_sample_count --page source --print-source sass,cuda;;
report) ncu_ report $S; grep -o "Profiling.*passes" "$B/report.txt" > out/passes.txt;;
gaps) starts gaps "$B/gaps";;
trace) (cd "$B" && tline profile -t cuda --force-overwrite=true -o gaps ./gaps >/dev/null 2>&1 && python3 "$H/trace.py" gaps.nsys-rep) > "$B/trace.txt" && cp "$B/trace.txt" out/trace.txt;;
kernsum) (cd "$B" && "$KC/tools/nsight_compute/host/target-linux-x64/nsys" stats --report cuda_gpu_kern_sum --force-export=true gaps.nsys-rep) 2>/dev/null | scrub > out/kernsum.txt;;
extra) starts extra "$B/extra";;
loops) starts loops "$B/loops";;
clock) starts clock "$B/loops" clock;;
loopcount) PROG=loops ncu_ loopcount --print-units base --metrics $M;;
extracount) PROG=extra ncu_ extracount --print-units base --metrics group:smsp__pcsamp_warp_stall_reasons,$M;;
pieces) ncu_ pieces --print-units base --metrics l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum,l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum;;
busy) starts busy "$B/cases" busy;;
tools) { nvcc --version | sed -n 4p; "$KC/tools/nsight_compute/ncu" --version | tail -1; nvidia-smi -i 0 --query-gpu=name,driver_version,power.limit --format=csv,noheader; date +%F; } > out/tools.txt;;
refused) (cd "$B" && card "$KC/tools/nsight_compute/ncu" --metrics dram__bytes_op_read.sum ./three once) 2>&1 | grep ERROR > out/refused.txt;;
*) starts $w "$B/cases" $w;;
esac; echo "$w done"; done

#!/bin/bash
# Every run of lesson 23, on two free NVIDIA cards. usage: bash run.sh <work folder outside the repo> [group ...]      groups: build hand room puzzle cases1 cases2 cases3 job ddp others1 others2 read; without one: all, in this order. Each needs the cards for less than 90 s, but build and read need none.
# Needs nvcc 13.2, PyTorch 2.16 (it brings NCCL), nsys. Compiled programs, dumps and traces stay in the work folder; cleaned text goes to out/. The cases that are not timed run two or three at a time.
set -u; H=$(cd "$(dirname "$0")" && pwd); W=${1:?work folder}; shift; mkdir -p "$W/dump" "$W/many"; cd "$W" || exit 1; N=${NCCL_HOME:-$CUDA_HOME/../nccl}; L="-I$N/include -L$N/lib -l:libnccl.so.2 -Xlinker -rpath=$N/lib"
T="torchrun --standalone --nproc-per-node 2"; NAME=$(hostname); clean() { sed "s/$NAME/computer/g" | python3 -B "$H/clean.py" > "$H/out/$1.txt"; }; thrice() { for i in 1 2 3; do echo "start $i"; "$@"; done 2>&1; }
export TORCH_FR_WAIT_TIMEOUT_DUMP_MILSEC=3000 TORCH_FR_DUMP_TEMP_FILE=$W/fr_       # else PyTorch writes its lists into ~/.cache/torch
one() { n=$1; shift; TORCH_FR_DUMP_TEMP_FILE="$W/many/fr_${n}_" "$@" > "many/$n.txt" 2>&1; }; gather() { f=$1; shift; for c in "$@"; do echo "== $c"; cat "many/$c.txt"; done | clean "$f"; }; case_() { one $1 $T "$H/hangs.py" $1; }
plain() { export MASTER_ADDR=127.0.0.1 MASTER_PORT=$2 WORLD_SIZE=2; (RANK=0 python "$H/hangs.py" $1 2>&1; echo "card 0's program ended with $?") & (RANK=1 python "$H/hangs.py" $1 2>&1; echo "card 1's program ended with $?") & wait; }
for g in ${@:-build hand room puzzle cases1 cases2 cases3 job ddp others1 others2 read}; do case $g in
build) nvcc -O3 -arch=sm_120 "$H/by_hand.cu" -o by_hand; nvcc -O3 -arch=sm_120 "$H/two_cards.cu" -o two_cards $L; nvcc -O3 -std=c++17 -arch=sm_120 "$H/more.cu" -o more $L;;
hand) thrice ./by_hand | clean by_hand; ./two_cards 2>&1 | clean two_cards; for m in links calls; do thrice ./more $m | clean $m; done; ./more missing 2>&1 | clean missing;;
room) for m in room shared; do thrice ./more $m | clean $m; done
  NCCL_DEBUG=INFO ./two_cards 2>&1 | grep -E "NCCL version|P2P is disabled between connected GPUs 0 and 1|via SHM" | clean info; awk '!a[$0]++' "$H/out/info.txt" > i && mv i "$H/out/info.txt"; nsys profile -t cuda -f true -o trace ./more trace > trace.log 2>&1;;
puzzle) thrice $T "$H/puzzle.py" | clean puzzle; $T "$H/first.py" 2>&1 | clean first;;
cases1) case_ right & case_ one_more & case_ thousand_more & wait; case_ order & case_ order_large & case_ other_call & wait;;
cases2) case_ other_type & case_ skipped & case_ dead & wait; case_ one_and_thousand & case_ border & wait;;
cases3) one simple env NCCL_PROTO=Simple $T "$H/hangs.py" one_more & one ll env NCCL_PROTO=LL $T "$H/hangs.py" thousand_more & wait;;
job) (for k in $(seq 20); do nvidia-smi --query-gpu=index,utilization.gpu,power.draw,clocks.sm --format=csv,noheader; sleep .7; done | clean smi) &
  TORCH_FR_WAIT_TIMEOUT_DUMP_MILSEC=15000 TORCH_FR_DUMP_TEMP_FILE=$W/dump/rank_ $T "$H/job.py" 2>&1 | clean job; wait; $T "$H/job_right.py" 2>&1 | clean job_right;;
ddp) for i in 1 2 3; do echo "start $i"; PYTHONPATH="$H/../../../../topic_pytorch_ecosystem/src/model" $T "$H/ddp_step.py" "$W" 2>&1; done | clean ddp;;
others1) (one plain_one plain one_more 29571) & (one plain_dead plain dead 29572) & wait;;
others2) one blocking env TORCH_NCCL_BLOCKING_WAIT=1 $T "$H/puzzle.py" & one detail_puzzle env TORCH_DISTRIBUTED_DEBUG=DETAIL $T "$H/puzzle.py" & one detail env TORCH_DISTRIBUTED_DEBUG=DETAIL $T "$H/job.py" & wait;;
read) gather hangs right one_more thousand_more border order order_large other_call other_type one_and_thousand skipped dead simple ll; gather others plain_one plain_dead blocking detail_puzzle detail
  nsys export --type sqlite --force-overwrite true -o trace.sqlite trace.nsys-rep > trace.log 2>&1; python3 -B "$H/kernels.py" trace.sqlite > "$H/out/kernels.txt"; torchfrtrace dump --prefix rank_ 2>&1 | clean frtrace; python3 -B "$H/lists.py" > "$H/out/lists.txt";;
*) echo "no group $g";; esac; done

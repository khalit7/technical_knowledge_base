#!/bin/bash
# bash run.sh [name ...]   the runs of lesson 7; out/<name>.txt keeps what each printed. Without names: all.
# Place: the lab's container on this PC's kernel (box: --cpus is the limit), "share" in the lab's virtual machine with its own kernel, the first line of "seen" plain on the PC.
# Runs that need pip's NumPy see the lab's Python folder as /work (V) with a copy of the program beside it.
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l7; V=$HOME/kb_data/os/venv; mkdir -p out "$W"
box() { local c=$1 n=$2; shift 2; "$L/timelock" "$L/box" -n os-l7-$n -c $c -t 290 "$@" 2>> "$W/err.txt"; }
pip() { local c=$1 n=$2 f=$3 e=$4; shift 4; cp $f "$V/.l7_$f"; box $c $n -m 6g -p 512 -d "$V" $PIN -x "--env=PYTHONPATH=/work/lib/python3.13/site-packages --env=PYTHONDONTWRITEBYTECODE=1 --shm-size=1g $e" -- sh -c "$*"; rm -f "$V/.l7_$f"; }
[ $# = 0 ] && set -- wide seen budget request sweep sweep4 passive many busy_threads spin loader evaluator share
for r; do echo "== $r"; case $r in
wide) for i in 1 2 3; do echo "- start $i"; for t in "" 2; do box 2 wide -- sh -c "python3 wide.py $t; cat /sys/fs/cgroup/cpu.stat"; done; done;;
seen) "$V/bin/python" seen.py; pip 2 seen seen.py "" python3 .l7_seen.py; PIN="-C 20,21" pip 2 seen seen.py "" python3 .l7_seen.py; pip 2 seen seen.py "--env=OMP_NUM_THREADS=2" python3 .l7_seen.py; pip 2 seen seen.py "--env=PYTHON_CPU_COUNT=2" python3 .l7_seen.py; pip 2 seen seen.py "--env=OPENBLAS_NUM_THREADS=2" python3 .l7_seen.py; for c in 0-9,16-25 0-3,16-19; do echo "pinned to $c"; PIN="-C $c" pip 2 seen seen.py "" python3 .l7_seen.py; done; PIN=;;
budget) box 2 budget -- python3 budget.py;;
request) for i in 1 2 3; do box 2 request -- sh -c 'python3 request.py 8; grep -E "periods|throttled " /sys/fs/cgroup/cpu.stat | tr "\n" " "; cat /sys/fs/cgroup/cpu.stat | grep usage'; done; box 2 request -- python3 request.py 4; box 8 request -- python3 request.py 8;;
sweep) for i in 1 2 3; do echo "- start $i"; box 2 sweep -- sh -c 'for t in 1 2 3 4 8 16; do python3 sweep.py $t; done; for t in 2 8 16; do OMP_WAIT_POLICY=passive python3 sweep.py $t; done'; done;;
sweep4) for i in 1 2 3; do echo "- start $i, limit 4"; box 4 sweep4 -- sh -c 'for t in 2 3 4 5 6 8 16; do python3 sweep.py $t; done'; echo "- start $i, limit 8"; box 8 sweep4 -- sh -c 'for t in 2 8; do python3 sweep.py $t; done'; done;;
many) for i in 1 2 3; do echo "- start $i"; for e in "" "--env=OMP_NUM_THREADS=1" "--env=OPENBLAS_THREAD_TIMEOUT=4" "--env=OMP_WAIT_POLICY=passive" "--env=OMP_WAIT_POLICY=passive --env=OPENBLAS_THREAD_TIMEOUT=4"; do echo "set: $e"; pip 2 many many.py "$e" "python3 .l7_many.py; cat /sys/fs/cgroup/cpu.stat | grep -E 'usage|nr_[pt]'"; done; done;;
passive) for i in 1 2 3; do echo "- start $i, limit 4"; box 4 passive -- sh -c 'for p in active passive; do for t in 2 3; do [ $p = passive ] && export OMP_WAIT_POLICY=passive; python3 sweep.py $t; done; done'; echo "- start $i, limit 8"; box 8 passive -- sh -c 'python3 sweep.py 8; OMP_WAIT_POLICY=passive python3 sweep.py 8'; done;;
busy_threads) pip 2 busy busy_threads.py "" python3 .l7_busy_threads.py;;
spin) box 4 spin -- sh -c 'gcc -O2 -fopenmp spin.c -o /tmp/spin && for i in 1 2 3; do /tmp/spin 4; done; OMP_WAIT_POLICY=passive /tmp/spin 4';;
evaluator) for i in 1 2 3; do echo "- start $i"; box 4 evaluator -- python3 evaluator.py; done;;
loader) for i in 1 2 3; do for c in 8 2; do echo "- start $i, limit $c"; box $c loader -- python3 loader.py 40 0 1 2 3 4 6; done; done;;
share) mkdir -p "$W/guest"; cp share.sh "$W/guest/"; (cd "$W/guest" && "$L/guest" -t 120 "bash share.sh") 2>&1 | tr -d '\r' | grep -E '^(- |weights|limit|GUEST kernel)';;
esac > "$W/$r.txt"; cp "$W/$r.txt" out/$r.txt; cat out/$r.txt; done

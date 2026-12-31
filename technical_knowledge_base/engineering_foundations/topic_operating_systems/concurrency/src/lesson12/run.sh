#!/bin/bash
# bash run.sh        every run of lesson 12 in the lab's container (kernel 6.8 of this PC); out/<name>.txt keeps what it printed
# bash run.sh times  2,000,000 additions with and without a lock (three starts, medians of 21 repeats)
# bash run.sh free   the same Python files on this PC with other Pythons: 3.10 (the system's), 3.14 free-threaded with and without its global lock
# bash run.sh cpus   what two threads of Python do at the same time (three starts)
# bash run.sh starts  how many of 300 fresh starts of race.c are wrong, three times
# bash run.sh futex  futex calls without strace: counters in a copy of the lock (container), perf stat for the library's lock (virtual machine)
# bash run.sh tsan   gcc's thread sanitizer on race.c with 100 additions, on this PC (inside Docker it cannot start here)
# CPUS="8 9 10 11" names the CPUs: choose ones that nobody uses, on different processor cores, whose twins (number + 16 on this PC) are idle as well
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l12; mkdir -p out "$W"; k=$1; set -- ${CPUS:-8 9 10 11}
case $k in
times) "$L/timelock" "$L/box" -n os-l12-times -c 4 -t 120 -C $1,$2,$3,$4 -- sh -c 'gcc -O2 -Wall -pthread -o /tmp/s sleeps.c && for i in 1 2 3; do /tmp/s 1 2; /tmp/s 1 1; /tmp/s 2 1; /tmp/s 4 1; /tmp/s 2 0; done' 2>&1 | grep -v ^BOX | tee out/times.txt;;
free) T=$(ls $HOME/kb_data/os/world/py/cpython-3.14*/bin/python3.14t | head -1); export PYTHONDONTWRITEBYTECODE=1; on="nice -n 15 taskset -c $1,$2"
   { for f in count_one count_len count count_lock; do for i in 1 2 3; do echo "3.10 $f $($on python3.10 $f.py)"; done; done
     for g in 1 0; do for f in count_one count_len count count_lock; do for i in 1 2 3; do echo "3.14 GIL=$g $f $(PYTHON_GIL=$g $on $T $f.py)"; done; done; done; python3.10 -V; $T -V; } | tee out/free.txt
   for i in 1 2 3; do PYTHON_GIL=0 $on $T cpus.py; done | tee out/cpus_free.txt;;
cpus) "$L/box" -n os-l12-cpus -c 4 -m 3g -t 100 -C $1,$2,$3,$4 -x --env=PYTHONDONTWRITEBYTECODE=1 -- sh -c "for i in 1 2 3; do taskset -c $1,$2 python3 cpus.py; done" 2>/dev/null | tee out/cpus.txt;;
starts) for i in 1 2 3; do "$L/box" -n os-l12-starts -c 2 -t 100 -C $1,$2 -- sh starts.sh $1 $2 $([ $i = 3 ] && echo more) 2>/dev/null; done | tee out/starts.txt
   "$L/box" -n os-l12-starts -c 3 -t 100 -C $1,$2 -- sh -c "echo '- while two endless loops of ours use the same two CPUs'; for c in $1 $2; do (while :; do :; done) & taskset -cp \$c \$! > /dev/null; done; sh starts.sh $1 $2" 2>/dev/null | tee out/starts_busy.txt;;
futex) "$L/box" -n os-l12-futex -c 4 -t 100 -C $1,$2,$3,$4 -- sh -c "gcc -O2 -Wall -pthread -o /tmp/f count_futex.c && for t in 1 2 4; do taskset -c $1,$2,$3,$4 /tmp/f \$t; done" 2>/dev/null | tee out/futex.txt
   G=$HOME/kb_data/os/review_work/l12/guest; mkdir -p "$G"; cp mutex.c sleeps.c futex_guest.sh "$G/"; "$L/guest" -d "$G" -t 100 -- sh futex_guest.sh 2>&1 | grep -v ^BOX | sed '/^GUEST exit/q' | tee out/futex_guest.txt;;
tsan) sed 's/i < 1000000/i < 100/' race.c > "$W/race100.c"; gcc -g -O1 -Wall -pthread -fsanitize=thread -o "$W/race100" "$W/race100.c"; { gcc --version | head -1; setarch -R nice -n 15 "$W/race100" 2>&1; echo "exit $?"; } | sed -e "s#$W/##g" -e 's/(pid=[0-9]*)/(pid=...)/' | tee out/tsan.txt;;
*) "$L/box" -n os-l12-all -c 4 -m 3g -t 280 -C $1,$2,$3,$4 -- bash in_box.sh $1 $2 > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"
   awk '/^=== /{f="out/" $2 ".txt"; if ($2 == "end") exit; printf "" > f; next} f{print > f}' "$W/all.txt"; ls out;;
esac

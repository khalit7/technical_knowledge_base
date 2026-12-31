#!/bin/bash
# bash run.sh        every run of lesson 1 in the lab's container (kernel 6.8 of this PC); out/<name>.txt keeps what it printed
# bash run.sh times  only the timings (when the computer is calm), with the course's timing slot, pinned to CPU 12; bash run.sh pc  the prices directly on the PC, and the buffer of Python 3.14; bash run.sh guest  the kernel's own line about halt
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l1; mkdir -p out "$W/guest"
case $1 in
times) "$L/timelock" "$L/box" -n os-l1-times -c 1 -C 12 -t 280 -- sh -c 'cp *.py *.c /tmp; cd /tmp; gcc -O2 -Wall -o cost cost.c; for i in 1 2 3; do ./cost; done; for i in 1 2 3; do python3 times.py; done; for i in 1 2 3; do for s in 1 10 100 1000 10000 100000; do python3 pieces.py $s; done; done; python3 slow.py; head -c 67108864 /dev/zero > big.bin; for s in 64 4096 1048576; do for i in 1 2 3; do python3 tiny_reads.py $s; done; done' > "$W/times.new" && grep -q '^1,048,576 bytes' "$W/times.new" && mv "$W/times.new" out/times.txt; cat out/times.txt;;
pc) mkdir -p "$W/nat"; cp cost.c usual.py "$W/nat/"; cd "$W/nat" || exit 1; gcc -O2 -w -o cost cost.c; for i in 1 2 3; do "$L/timelock" taskset -c 12 nice -n 15 ./cost; done > "$OLDPWD/out/times_pc.txt"; cat "$OLDPWD/out/times_pc.txt"
   PY=$(ls $HOME/kb_data/os/world/py/cpython-3.14*/bin/python3.14t | head -1); echo 'for i in range(1000): print("step", i)' > many.py; { $PY --version; for f in usual many; do nice -n 15 strace -e trace=write -o t $PY $f.py > o; echo "$f.py to a file: $(grep -c '^write(' t) write calls"; done; } > "$OLDPWD/out/python314.txt"; cat "$OLDPWD/out/python314.txt";;
guest) cp halt.c "$W/guest/"; cd "$W/guest"; "$L/guest" 'uname -r; gcc -O2 -o /tmp/halt halt.c; /tmp/halt; echo "exit code $?"; dmesg | tail -2' > "$W/guest.txt" 2>&1; cat "$W/guest.txt";;
*) "$L/box" -n os-l1-all -t 280 -- bash in_box.sh > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"
   awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$W/all.txt"; ls out;;
esac

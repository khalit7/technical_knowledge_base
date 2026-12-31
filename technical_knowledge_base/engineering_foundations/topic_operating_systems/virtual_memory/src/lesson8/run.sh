#!/bin/bash
# bash run.sh        the runs in the lab's container (the PC's kernel 6.8); out/<name>.txt keeps what each printed
# bash run.sh guest  the runs that need root (frame numbers, the kernel's log, perf's counts), in a virtual machine (kernel 6.12)
# bash run.sh guest "walk far"  only these parts (frames.txt is kept from the first run: the text quotes its address)
# bash run.sh times  the only times of the lesson, in the course's timing slot, pinned to CPU 12, three program starts of 21 repeats each
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l8; mkdir -p out "$W/guest"
split() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
case $1 in
times) cat /proc/loadavg | cut -d' ' -f1-3; "$L/timelock" "$L/box" -n os-l8-times -c 1 -C 12 -t 200 -- sh -c 'gcc -O2 -Wall -o /tmp/far far.c; for i in 1 2 3; do for k in 1024 131072; do /tmp/far $k small 1000000 21; /tmp/far $k huge 1000000 21; done; done' > "$W/times.new" && [ "$(wc -l < "$W/times.new")" = 12 ] && cp "$W/times.new" out/times.txt; cat out/times.txt;;
guest) cp *.py *.c in_guest.sh "$W/guest/"; cd "$W/guest"; "$L/guest" -t 290 -- "uname -r; ONLY='$2' bash in_guest.sh" > "$W/guest.txt" 2>&1; cd - > /dev/null; sed -i '/^GUEST exit/,$d' "$W/guest.txt"; split "$W/guest.txt"; cat out/far.txt | head -20;;
*) "$L/box" -n os-l8-all -t 200 -x --cap-add=SYS_PTRACE -- bash in_box.sh > "$W/all.txt" 2>&1; tail -1 "$W/all.txt"; sed -i '/^BOX exit/d' "$W/all.txt"; split "$W/all.txt"; ls out;;
esac

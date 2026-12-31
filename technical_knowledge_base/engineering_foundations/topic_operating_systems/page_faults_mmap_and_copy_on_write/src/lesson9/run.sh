#!/bin/bash
# bash run.sh        the runs in the lab's container (the PC's kernel 6.8, 2.1 GB); out/<name>.txt keeps what each printed
# bash run.sh guest  the runs in which files must first be forgotten, in a virtual machine (kernel 6.12) with a disk of its own
# bash run.sh times  the only time of the lesson, in the course's timing slot, three program starts of 21 repeats
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l9; mkdir -p out "$W/guest"
split() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
case $1 in
times) cut -d' ' -f1-3 /proc/loadavg; "$L/timelock" "$L/box" -n os-l9-times -c 1 -C 12 -- sh -c 'export NUMPY_MADVISE_HUGEPAGE=0; for i in 1 2 3; do python3 times.py; done' > out/times.txt; "$L/timelock" "$L/box" -n os-l9-parts -c 1 -C 12 -- sh -c 'gcc -O2 -o /tmp/parts parts.c; for i in 1 2 3; do /tmp/parts; done' > out/parts.txt; cat out/times.txt out/parts.txt;;
guest) cp *.py in_guest.sh "$W/guest/"; ( cd "$W/guest"; "$L/guest" -t 280 -D "$W/guest/disk.img" -S 700M -- 'bash in_guest.sh' > "$W/guest.txt" 2>&1; rm -f disk.img ); sed -i -e 's/\r//' -e '/^GUEST exit/,$d' "$W/guest.txt"; split "$W/guest.txt"; cat out/torch_faults.txt out/rows.txt;;
*) "$L/box" -n os-l9-all -m 2000m -t 280 -x --shm-size=256m -- bash in_box.sh > "$W/all.txt" 2>&1; tail -1 "$W/all.txt"; sed -i '/^BOX exit/d' "$W/all.txt"; split "$W/all.txt"; tail -n 20 out/*.txt;;
esac

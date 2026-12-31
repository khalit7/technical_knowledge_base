#!/bin/bash
# bash run.sh        the small programs in the lab's container (kernel 6.8 of this PC, about 1 minute); out/<name>.txt keeps what each printed
# bash run.sh guest  collector.py with 100 and 10,000 connections, the count of looks, files and io_uring, in the lab's virtual machine (Linux 6.12; about 3 minutes)
# bash run.sh more   the runs of the expert review: the GIL, where threads sleep, memory of a thread, io_uring's time (more/in_guest.sh; about 4 minutes)
# bash run.sh last   the runs of the last check (more/in_box.sh; container, about 1 minute)
# bash run.sh cost   what one question costs with 10 to 10,000 pipes (container, one CPU, three starts, timelock). CPU=20 names the CPU; its twin (16 away) should be idle
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l14; mkdir -p out "$W/guest"; C=${CPU:-20}
cut3() { awk '/^=== /{f=$2; for (i = 3; i <= NF; i++) f = f "_" $i; f="out/" f ".txt"; if ($2 == "end") exit; printf "" > f; next} f{print > f}' "$1"; }
case $1 in
guest) cp *.py *.c *.sh "$W/guest/"; "$L/guest" -d "$W/guest" -t 290 -- 'sh in_guest.sh' 2>&1 | grep -v '^\[' > "$W/guest.txt"; head -1 "$W/guest.txt"; cut3 "$W/guest.txt";;
last) "$L/box" -n os-l14-last -c 2 -t 150 -x --cap-add=SYS_PTRACE -- bash more/in_box.sh > "$W/last.txt" 2> "$W/last.err"; tail -2 "$W/last.err"; cut3 "$W/last.txt";;
more) cp *.py "$W/guest/"; cp -r more "$W/guest/"; "$L/guest" -d "$W/guest" -t 300 -- 'sh more/in_guest.sh' 2>&1 | grep -v '^\[' > "$W/more.txt"; head -1 "$W/more.txt"; cut3 "$W/more.txt";;
cost) cat /proc/loadavg; "$L/timelock" "$L/box" -n os-l14-cost -c 2 -t 120 -C $C -- sh -c 'gcc -O2 -Wall -o /tmp/c cost.c && for i in 1 2 3; do for n in 10 100 1000 10000; do /tmp/c $n; done; done' 2>/dev/null | tee out/cost.txt;;
*) "$L/box" -n os-l14-all -c 2 -t 200 -C $C,$((C + 1)) -- bash in_box.sh > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"; cut3 "$W/all.txt";;
esac; ls out

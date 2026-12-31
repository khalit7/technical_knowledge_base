#!/bin/bash
# bash run.sh        every run of lesson 5 in the lab's container (kernel 6.8 of this PC), on free CPUs; out/<name>.txt keeps what it printed
# bash run.sh times  the cost of a switch (three starts, medians of 21 repeats);  bash run.sh load  the load average in the lab's virtual machine (kernel 6.12)
# bash run.sh only "switches wake"  only these blocks;  bash run.sh guest  three programs on two CPUs, and nice across sessions, in the lab's virtual machine
# CPUS="26 25 24 27" names the CPUs: choose ones that nobody uses
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l5; mkdir -p out "$W"; ONLY=; [ "$1" = only ] && ONLY=$2; set -- "$1" ${CPUS:-26 25 24 27}
case $1 in
times) "$L/timelock" "$L/box" -n os-l5-times -c 2 -C $2 -- sh -c "gcc -O2 -Wall -o /tmp/p pingpong.c && for i in 1 2 3; do /tmp/p $2; done" 2>&1 | grep -v ^BOX | tee out/times.txt;;
load) : > out/load.txt; for k in busy disk; do mkdir -p "$W/guest_$k"; cp load.sh "$W/guest_$k/"; (cd "$W/guest_$k" && "$L/guest" -t 290 -D "$W/guest_$k/disk.img" -S 256M "bash load.sh $k" > "$W/load_$k.txt" 2>&1; rm -f disk.img); tr -d '\r' < "$W/load_$k.txt" | grep -E '^(kernel|at) ' | tee -a out/load.txt; done;;
guest) mkdir -p "$W/guest_moves"; cp moves.py sessions.py turns.py "$W/guest_moves/"; (cd "$W/guest_moves" && "$L/guest" -t 100 "for i in 1 2 3 4 5 6 7 8; do echo '- 3 programs, 2 CPUs'; python3 moves.py 3 1,2; done; python3 sessions.py 1 10; python3 turns.py 1 0; grep ^CONFIG_HZ= /boot/config-*; true") 2>&1 | tr -d '\r' > "$W/guest_moves.txt"; grep -E '^(- |  busy)' "$W/guest_moves.txt" > out/guest_moves.txt; grep -E '(kernel .*autogroup|session)' "$W/guest_moves.txt" > out/guest_sessions.txt; grep -E '(^against|CONFIG_HZ=)' "$W/guest_moves.txt" > out/guest_turns.txt;;
*) t=$(( $2 ^ 16 )); "$L/timelock" "$L/box" -n os-l5-all -c 6 -t 290 -C $2,$3,$4,$5,$t -- bash in_box.sh $2 $3 $4 $5 $t "$ONLY" > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"
   awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$W/all.txt"; [ -z "$ONLY" ] || exit 0; gcc -O2 -Wall -o "$W/stops" stops.c; for i in 1 2 3; do nice -n 15 "$W/stops" $2; done > out/stops.txt; ls out;;
esac

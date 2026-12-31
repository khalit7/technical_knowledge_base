#!/bin/bash
# bash run.sh        every run of lesson 6 in the lab's container (kernel 6.8 of this PC); out/<name>.txt keeps what it printed
# bash run.sh only "puzzle wake"  only these blocks;  bash run.sh guest  asking for a slice, and real-time, in the lab's virtual machine (kernel 6.12)
# CPU=26 names the CPU: choose one whose core (this number and the one 16 away) nobody uses
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l6; mkdir -p out "$W"; C=${CPU:-26}; ONLY=; [ "$1" = only ] && ONLY=$2
cut_up() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
if [ "$1" = guest ]; then mkdir -p "$W/g"; cp in_guest.sh wake.c fifo.py "$W/g/"; (cd "$W/g" && "$L/timelock" "$L/guest" -t 200 "bash in_guest.sh") 2>&1 | tr -d '\r' > "$W/guest.txt"; cut_up "$W/guest.txt"; exit; fi
"$L/timelock" "$L/box" -n os-l6-runs -c 2 -t 290 -C $C -- bash in_box.sh $C "$ONLY" > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"; cut_up "$W/all.txt"; ls out

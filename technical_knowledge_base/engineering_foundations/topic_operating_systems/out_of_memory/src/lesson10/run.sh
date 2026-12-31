#!/bin/bash
# bash run.sh        every run in the lab's container (the PC's kernel 6.8), each with its own hard memory limit and without swap; out/<name>.txt keeps what it printed
# bash run.sh guest  the runs in a virtual machine with 1 or 2 GB (kernel 6.12): a whole machine out of memory, swap, kernel settings
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l10; mkdir -p out "$W/guest"
split() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} /^GUEST exit/{exit} f{print > f}' "$1"; }
if [ "$1" = guest ]; then
  cp *.py in_guest.sh "$W/guest/"
  g() { local M=$1 S=$2; shift 2; ( cd "$W/guest"; "$L/guest" -M $M -t 200 -k psi=1 ${S:+-D "$W/guest/disk.img" -S $S} -- "bash in_guest.sh $*" > "$W/g_$1$2.txt" 2>&1; rm -f disk.img ); sed -i 's/\r//' "$W/g_$1$2.txt"; split "$W/g_$1$2.txt"; }
  for part in ${2:-free kill group swap strict stock}; do case $part in free) g 2048 1500M free;; kill) g 1024 '' kill 0; g 1024 '' kill 500;; group) g 2048 '' group;; swap) g 1024 1500M swap;; stock) g 2048 1500M stock;; strict) g 1024 '' strict;; esac; done
else
  for part in ${1:-versions:500 free:500 job:500 who:600 way:500 promises:500 kills:500 workers:1000 item:2000 sum:2000 buffer:2000 own_pieces:2000 again:300 gaps:2000}; do
    n=${part%:*}; x=; [ $n = way ] && x=--shm-size=300m
    "$L/box" -n os-l10-$n -m ${part#*:}m -c 2 -t 120 ${x:+-x "$x"} -- bash in_box.sh $n > out/$n.txt 2> "$W/err.txt"; echo "$n: $(grep BOX "$W/err.txt")"
  done
fi

#!/bin/bash
# bash run.sh       every run of lesson 3 in the lab's container (kernel 6.8 of this PC); out/<name>.txt keeps what each printed
# bash run.sh shm   the DataLoader with four sizes of /dev/shm, ten times each (about 6 minutes)
# bash run.sh counts   400 MB into /dev/shm under a memory limit of 256 MB
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l3; mkdir -p out "$W"
cut3() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
rm -rf "$W/box"; mkdir -p "$W/box"; cp *.py *.sh "$W/box/"
if [ "$1" = counts ]; then   # does /dev/shm count as memory of the container?
for i in 1 2 3; do "$L/box" -n os-l3-mem -m 256m -d "$W/box" -x "--init --shm-size=1g" -- sh -c 'head -c 400m /dev/zero > /dev/shm/x; echo "exit code of head: $?"' 2>&1; done > out/shm_counts.txt; cat out/shm_counts.txt; exit; fi
if [ "$1" != shm ]; then
"$L/box" -n os-l3-all -d "$W/box" -t 290 -x "--init --cap-add=SYS_PTRACE --shm-size=1g" -- bash in_box.sh > "$W/all.txt" 2> "$W/all.err"; tail -3 "$W/all.err"; cut3 "$W/all.txt"
ls out; exit; fi
{ for s in 128m 180m 192m 256m; do for i in $(seq 10); do echo "=== shm_$s"_$i; "$L/box" -n os-l3-shm -d "$W/box" -x "--init --shm-size=$s" -- sh -c 'df -h /dev/shm; python3 pictures.py 2>&1 | grep -v "^ \|^$" | tail -1'; done; done; } > "$W/shm.txt" 2>/dev/null
awk '/^===/{print $2; next} /^shm/{print "   /dev/shm " $2; next} !/^Filesystem/{print "   " $0}' "$W/shm.txt" > out/shm.txt; cat out/shm.txt; ls out

#!/bin/bash
# bash run.sh        in the lab's container (the PC's kernel 6.8); out/<name>.txt keeps what each printed
# bash run.sh guest  in a virtual machine (kernel 6.12, 4 GB) with a disk of its own that may be made cold and slow
# bash run.sh small  the same with 1 GB of memory: the cache too small for the file, and the paused writer
# bash run.sh room   only its first part
# bash run.sh more   what one call asks for; the emptied log; a save with O_DIRECT; ps
# bash run.sh full   the disk of 100 MB that stays full
# bash run.sh disk12 the same, reads of 12,288 bytes, 32 at a time
# bash run.sh disk   what the PC's own disk can do (fio, only reads), in the course's timing slot
cd "$(dirname "$0")" || exit 1; L=$HOME/kb_data/os/lab; W=$HOME/kb_data/os/review_work/l15; mkdir -p out "$W/guest"
split() { awk '/^=== /{f="out/" $2 ".txt"; printf "" > f; next} f{print > f}' "$1"; }
vm() { cp *.py *.sh ../../../src/world/job/make_data.py "$W/guest/"; ( cd "$W/guest"; rm -f disk.img; "$L/guest" "$@" > "$W/$job.txt" 2>&1; rm -f disk.img ); sed -i -e 's/\r//' -e 's/\x1b\[[0-9;]*m//g' -e '/^GUEST exit/,$d' "$W/$job.txt"; }
job=$1; case $1 in
guest) vm -t 290 -D "$W/guest/disk.img" -S 700M -- 'bash in_guest.sh'; split "$W/guest.txt";;
small) vm -M 1024 -t 290 -D "$W/guest/disk.img" -S 700M -- 'bash in_guest_small.sh'; split "$W/small.txt";;
more) vm -t 200 -D "$W/guest/disk.img" -S 700M -- 'bash in_guest_more.sh'; split "$W/more.txt";;
room) vm -M 1024 -t 290 -D "$W/guest/disk.img" -S 700M -- 'bash in_guest_small.sh room'; split "$W/room.txt";;
full) vm -t 60 -D "$W/guest/disk.img" -S 100M -- 'mkfs.ext4 -q -m 0 /dev/vdb; mkdir -p /mnt/logs; mount /dev/vdb /mnt/logs; bash deleted.sh'; sed 1d "$W/full.txt" > out/deleted.txt;;
disk) mkdir -p "$W/fio"; cp fio.sh "$W/fio/"; "$L/timelock" "$L/box" -n os-l15-fio -c 2 -C 12,13 -t 200 -d "$W/fio" -- sh fio.sh > out/fio.txt; rm -rf "$W/fio" 2>/dev/null;;
disk12) mkdir -p "$W/fio"; cp fio.sh "$W/fio/"; "$L/timelock" "$L/box" -n os-l15-fio -c 2 -C 12,13 -t 200 -d "$W/fio" -- sh fio.sh 12k > out/fio12.txt; rm -rf "$W/fio" 2>/dev/null;;
*) trap "rm -f make_data.py" EXIT; cp ../../../src/world/job/make_data.py .; "$L/box" -n os-l15-names -- sh names.sh > out/names_all.txt 2>&1; "$L/box" -n os-l15-calls -x --cap-add=SYS_PTRACE -t 200 -d "$PWD" -- sh -c 'mkdir /tmp/x; cp /work/*.py /work/*.sh /tmp/x; sh files_calls.sh' > out/calls.txt 2>&1;;
esac

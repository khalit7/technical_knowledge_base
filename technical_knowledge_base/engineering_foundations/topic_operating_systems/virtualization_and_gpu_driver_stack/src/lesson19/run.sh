#!/bin/bash
# bash run.sh [pc|count|time|share|start|boot|crash]   every run of lesson 19; out/<name>.txt keeps what each printed. Nothing here changes the PC: root is only used inside the lab's virtual machine.
# The random jumps through memory (far.c) are run by ../exp/far_boots.sh, output ../raw/far_boots.txt; the kinds of VM exit by ../exp/exits.py, output ../raw/exits.txt.
# Needs the lab of the course (~/kb_data/os/lab) and, for the machine in the machine, a folder q with QEMU 10.0, its libraries and a kernel (vmlinuz), copied from the lab's image os-qemu:1; 70 MB, not kept in the repo.
cd "$(dirname "$0")" || exit 1; O=$PWD/out; W=$HOME/kb_data/os/review_work/l19/g; mkdir -p "$O" "$W"; cp *.c *.py *.sh "$W/"; L=$HOME/kb_data/os/lab
part() { [ -z "$1" ] || [ "$1" = "$2" ]; }; cut_up() { tr -d '\r' | awk -v o="$O" '/^=== /{f=o "/" $2 ".txt"; printf "" > f; next} f && !/^GUEST exit|sysrq: Power|reboot: Power/ {print > f}'; }
guest() { $L/guest -t 295 -d "$W" -- "sh in_guest.sh $1" < /dev/null | cut_up; }
part "$1" pc && { { echo "=== see_pc"; sh see.sh; echo "=== detect_pc"; systemd-detect-virt; echo "=== uname_container"; docker run --rm --name os-l19-uname --network none python:3.13-slim uname -r; echo "=== see_container"; $L/box -n os-l19-see -d "$W" -- sh see.sh 2> /dev/null
  echo "=== iommu_type"; cat /sys/kernel/iommu_groups/*/type | sort | uniq -c; echo "=== iommu"; echo "groups: $(ls /sys/kernel/iommu_groups | wc -l)"; for d in /sys/bus/pci/devices/*; do [ "$(cat $d/vendor)$(cut -c1-4 $d/class)" = 0x10de0x03 ] && { g=$(basename $(readlink $d/iommu_group)); echo "group of a graphics card: $(for e in /sys/kernel/iommu_groups/$g/devices/*; do cut -c1-6 $e/class; done | sort | tr '\n' ' ')"; }; done; }| cut_up; }
part "$1" count && guest count
part "$1" time && { gcc -O2 -Wall -o $W/cost cost.c; $L/timelock bash -c "cd $W; for i in 1 2 3; do echo \"=== cost_pc\$i\"; nice -n 15 taskset -c 13 ./cost; done" | cut_up; guest time; }
part "$1" share && guest share
part "$1" start && guest start
part "$1" boot && for i in 1 2 3; do echo "=== boot$i"; $L/guest -t 20 -d "$W" -- 'cat /proc/uptime; free -k | grep Mem' < /dev/null; done | cut_up
part "$1" crash && { echo "=== crash"; python3 crash.py "$W"; } | cut_up
exit 0

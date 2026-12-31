#!/bin/bash
# Lesson 0's runs: bash lesson0/run_all.sh [name ...]   (from src/). Outputs go to lesson0/out/. Needs the course's lab (~/kb_data/os/lab: box = a container on this PC's kernel, guest = a virtual machine with its own).
# alone: the puzzle; terminals: the same line started twice; switches: how often the CPU changes hands; wrong, power: in the guest (a wrong write, the disk, a power cut on a second, empty disk);
# walls: user, container, guest; count, time: the job in five phases. 'time' holds the lab's timing lock.
cd "$(dirname "$0")" || exit 1; H=$PWD; LAB=$HOME/kb_data/os/lab; T=$(mktemp -d "$HOME/kb_data/os/review_work/l0/run.XXXX"); mkdir -p out; cp ./*.py ../world/job/*.py "$T"/; cd "$T" || exit 1
box() { "$LAB/box" -n os-l0-$RANDOM "$@" 2>&1 | grep -a -v "^BOX "; }
guest() { "$LAB/guest" "$@" 2>&1 | tr -d '\r' | grep -a -v -e reboot -e sysrq -e '^$'; }
alone() { box -c 2 -- python3 alone.py; }
terminals() { for i in 1 2; do box -- python3 -c 'box = [0]; print(hex(id(box)))'; done; }
switches() { for i in 1 2 3; do echo "run $i"; box -c 2 -- python3 switches.py; done; }
wrong() { cat > w.sh <<'W'
python3 -c 'import ctypes; ctypes.memset(4096, 1, 1)'
python3 -c 'open("/dev/vdb", "r+b")' 2>&1 | tail -1
W
  guest -D "$T/w.img" -S 64M -- 'setpriv --reuid 1000 --regid 1000 --clear-groups bash w.sh'; }
power() { for i in 1 2 3; do echo "== run $i"; rm -f k.img; guest -D "$T/k.img" -S 64M -- 'mkfs.ext4 -q /dev/vdb' >/dev/null
  guest -D "$T/k.img" -X 'CUT NOW' -- 'mount /dev/vdb /mnt; python3 power.py write'; guest -D "$T/k.img" -- 'mount /dev/vdb /mnt; python3 power.py look'; done; }
names() { for i in 1 2; do echo "== run $i"; rm -f k.img; guest -D "$T/k.img" -S 64M -- 'mkfs.ext4 -q /dev/vdb' >/dev/null    # the same two files, nobody waits: is there a name after the cut?
  guest -D "$T/k.img" -X 'CUT NOW' -- 'mount /dev/vdb /mnt; echo -n hello > /mnt/a.txt; echo -n hello > /mnt/b.txt; ls /mnt; echo CUT NOW; sleep 30'; guest -D "$T/k.img" -- 'mount /dev/vdb /mnt; echo "after the cut:"; ls /mnt'; done; }
walls() { echo '$ cat /etc/shadow      as an ordinary user, in a container'; box -x --user=1000:1000 -- sh -c 'cat /etc/shadow 2>&1'
  echo '$ uname -r             on the PC'; uname -r; echo '$ uname -r             in a container on the PC'; box -- uname -r; echo '$ uname -r             in a virtual machine on the PC'; guest -- 'uname -r' | sed -n 2p
  echo 'processes that a shell in a container can see (itself, ls and wc):'; box -- sh -c 'ls -d /proc/[0-9]* | wc -l'; }
killed() { printf 'x = []\nwhile True: x.append(bytearray(10_000_000))\n' > eat.py; box -m 200m -- bash -c 'python3 eat.py; true' 2>&1; }   # takes memory until the container's limit
count() { box -c 4 -C 8-11 -t 200 -- python3 job_phases.py count; }
calls() { for i in 1 2; do echo "run $i"; box -c 4 -C 8-11 -t 200 -- python3 job_phases.py calls; done; }   # the same count twice more: how much it varies, and which calls the training part makes
time_() { "$LAB/timelock" "$LAB/box" -n os-l0-time -c 4 -C 8-11 -t 290 -- python3 job_phases.py time 21 2>/dev/null; }
end() { "$LAB/timelock" "$LAB/box" -n os-l0-end -c 4 -C 8-11 -t 290 -- python3 job_phases.py end 2>/dev/null; }
for n in ${*:-alone terminals switches wrong power names walls killed count calls time end}; do f=$n; [ $n = time ] && f=time_; $f | sed -e "s#$HOME#~#g" -e "s#$USER#you#g" > "$H/out/$n.txt"; echo "== $n"; cat "$H/out/$n.txt"; done
rm -rf "$T"

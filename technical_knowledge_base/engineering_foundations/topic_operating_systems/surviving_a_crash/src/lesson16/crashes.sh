#!/bin/bash
# The puzzle, the three kinds of crash and the state of the file system after a cut. W=<folder outside the repository> bash crashes.sh > out/crashes.txt
. "$(dirname "$0")/lib.sh"; cp "$(dirname "$0")"/*.py $W/
OLD="python3 -c \"open('ckpt','wb').write(b'old!'*250000)\"; sync; sleep 1"
for r in 1 2 3; do echo "ROUND $r"
for old in no yes; do for s in 1 8; do [ $old = yes ] && pre=$OLD || pre='sync; sleep 1'
 first 64M CUTNOW "$MK; $pre; python3 /work/save.py; sleep $s; echo CUTNOW; sleep 5"
 echo "PUZZLE old file: $old, cut $s s after '$(grep -a ^saved $W/a.txt)': $(after 'mount /dev/vdb /mnt; cd /mnt; python3 /work/look.py; cd /; umount /mnt; e2fsck -fn /dev/vdb >/dev/null 2>&1; echo "e2fsck exit $?"; dmesg | grep -o "vdb): recovery complete"' | tr '\n' '|')"; done; done
for how in write flush fsync; do for crash in kill panic power; do
 case $crash in kill) w=""; end="pkill -9 -f three.py; sleep .5; ls -l note; sync";; panic) w=""; end="echo c > /proc/sysrq-trigger; sleep 5";; power) w=CUTNOW; end="echo CUTNOW; sleep 5";; esac
 first 64M "$w" "$MK; sync; sleep 1; python3 /work/three.py $how & sleep 2; $end"
 echo "THREE $how, $crash: $(after 'mount /dev/vdb /mnt; cd /mnt; if [ -e note ]; then wc -c < note; else echo missing; fi')"; done; done; done
rm -f $W/d.img

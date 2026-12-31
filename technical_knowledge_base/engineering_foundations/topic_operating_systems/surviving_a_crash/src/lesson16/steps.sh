#!/bin/bash
# Cuts the power after each step of steps.py. W=<folder outside the repository> bash steps.sh > out/steps.txt
. "$(dirname "$0")/lib.sh"; cp "$(dirname "$0")"/*.py $W/
one(){ # way, step, wait in seconds, mount options
 first 64M CUTNOW "mkfs.ext4 -q -b 4096 /dev/vdb; mount ${4:+-o $4} /dev/vdb /mnt; cd /mnt; python3 /work/steps.py $1 $2 $3"
 printf '%-16s wait %-3s %-18s cut after %-28s -> %s\n' $1 $3 "${4:-defaults}" "$(grep -a "^STEP $2" $W/a.txt | tail -1 | cut -c6-)" "$(after 'mount /dev/vdb /mnt; cd /mnt; python3 /work/look.py' | cut -c7-)"; }
for r in 1 2 3; do echo "round $r"
for s in 0 1 2 3 4 5 6; do one beside $s 0.2; done
for s in 1 2 3 4 5 6; do one beside $s 8; done
for s in 1 2 3 4; do one in-place $s 0.2; done
for s in 1 2 3 4; do one in-place $s 8; done
one no-file-fsync 6 0.2; one no-file-fsync 6 0.2 noauto_da_alloc; one no-file-fsync 5 8; one no-file-fsync 5 8 noauto_da_alloc; one no-folder-fsync 5 0.2; one no-folder-fsync 5 8; one beside 6 0.2 noauto_da_alloc
done
rm -f $W/d.img

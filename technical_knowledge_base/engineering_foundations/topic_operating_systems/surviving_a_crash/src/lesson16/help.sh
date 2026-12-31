#!/bin/bash
# How sure is ext4's help? No fsync of the file, rename, fsync of the folder, default options; the power goes 0.2 s later. Ten times. W=<folder outside the repository> bash help.sh > out/help.txt
. "$(dirname "$0")/lib.sh"; cp "$(dirname "$0")"/*.py $W/
for r in 1 2 3 4 5 6 7 8 9 10; do
 first 64M CUTNOW "mkfs.ext4 -q -b 4096 /dev/vdb; mount /dev/vdb /mnt; cd /mnt; python3 /work/steps.py no-file-fsync 6 0.2"
 echo "no fsync of the file, fsync of the folder, cut 0.2 s later: $(after 'mount /dev/vdb /mnt; cd /mnt; python3 /work/look.py; uname -r')" | tr '\n' ' '; echo; done
rm -f $W/d.img

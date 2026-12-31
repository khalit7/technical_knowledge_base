#!/bin/bash
# A large file: 60 MB on the practice disk (10,000,000 bytes a second), renamed over an old one without any fsync, cut 2, 8 or 16 s later. W=<folder outside the repository> bash big.sh > out/big.txt
. "$(dirname "$0")/lib.sh"; cp "$(dirname "$0")"/*.py $W/
for r in 1 2 3; do for s in 2 8 16; do
 first 400M CUTNOW "$MK; python3 -c \"open('ckpt','wb').write(b'old!'*15_000_000)\"; sync; sleep 1; echo '+io +memory' > /sys/fs/cgroup/cgroup.subtree_control; mkdir /sys/fs/cgroup/slow; echo \"\$(cat /sys/block/vdb/dev) wbps=10000000\" > /sys/fs/cgroup/slow/io.max; echo \$\$ > /sys/fs/cgroup/slow/cgroup.procs; python3 /work/big.py $s"
 echo "60 MB, no fsync, cut $s s after the rename: $(after 'mount /dev/vdb /mnt; cd /mnt; python3 /work/big_look.py' | grep -a FOUND)"; done; done
rm -f "${W:?}/d.img"

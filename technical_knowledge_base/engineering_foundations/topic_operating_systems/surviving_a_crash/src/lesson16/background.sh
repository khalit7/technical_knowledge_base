mkfs.ext4 -q -b 4096 /dev/vdb; mount /dev/vdb /mnt; cd /mnt; cp /work/background.py /work/job_save.py .; sync
echo '+io +memory' > /sys/fs/cgroup/cgroup.subtree_control; mkdir /sys/fs/cgroup/slow
echo "$(cat /sys/block/vdb/dev) wbps=10000000 wiops=1000 rbps=10000000 riops=1000" > /sys/fs/cgroup/slow/io.max; echo $$ > /sys/fs/cgroup/slow/cgroup.procs
for r in 1 2 3; do for w in wait 'no copy' copy; do rm -f step*; python3 background.py "$w"; done; done

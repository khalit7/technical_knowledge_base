mkfs.ext4 -q -b 4096 /dev/vdb; mount /dev/vdb /mnt; cd /mnt
echo '+io +memory' > /sys/fs/cgroup/cgroup.subtree_control; D=$(cat /sys/block/vdb/dev); mkdir /sys/fs/cgroup/slow
echo "$D wbps=10000000 wiops=1000 rbps=10000000 riops=1000" > /sys/fs/cgroup/slow/io.max
echo "-- free disk"; python3 /work/cost.py; echo $$ > /sys/fs/cgroup/slow/cgroup.procs; for i in 1 2 3; do echo "-- practice disk"; python3 /work/cost.py; done

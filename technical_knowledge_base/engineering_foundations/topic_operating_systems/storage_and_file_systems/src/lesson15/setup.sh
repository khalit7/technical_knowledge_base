mkfs.ext4 -q /dev/vdb; mkdir -p /mnt/d; mount /dev/vdb /mnt/d; cp *.py /mnt/d; cd /mnt/d; python3 make_data.py /mnt/d/data.bin; sync
export PYTHONDONTWRITEBYTECODE=1
forget() { sync; echo 3 > /proc/sys/vm/drop_caches; }
echo '+io +memory' > /sys/fs/cgroup/cgroup.subtree_control; D=$(cat /sys/block/vdb/dev)
mkdir /sys/fs/cgroup/slow /sys/fs/cgroup/watch /sys/fs/cgroup/room; echo "$D rbps=10000000 riops=1000 wbps=10000000 wiops=1000" > /sys/fs/cgroup/slow/io.max
in_group() { g=$1; shift; sh -c 'echo $$ > /sys/fs/cgroup/'$g'/cgroup.procs; exec "$@"' sh "$@"; }
slow() { in_group slow "$@"; }

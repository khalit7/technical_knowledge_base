# KILL against three waits for a slow disk (called by run.sh guest, in the course's virtual machine; it is limited to 64 KiB a second on its second, empty disk).
uname -r; mkfs.ext4 -q /dev/vdb; mkdir -p /m; mount /dev/vdb /m; dd if=/dev/zero of=/m/f bs=64K count=16 2>/dev/null; sync
echo +io > /sys/fs/cgroup/cgroup.subtree_control 2>/dev/null; mkdir -p /sys/fs/cgroup/slow; echo "$(cat /sys/block/vdb/dev) rbps=65536 wbps=65536" > /sys/fs/cgroup/slow/io.max || exit 1
cat > /w.py <<'P'
import mmap, os, sys
if sys.argv[1] == 'fsync':
    f = open('/m/new', 'wb'); f.write(b'x' * 524288); f.flush(); os.fsync(f.fileno())
elif sys.argv[1] == 'read': open('/m/f', 'rb').read()
else: os.readv(os.open('/m/f', os.O_RDONLY | os.O_DIRECT), [mmap.mmap(-1, 524288)])
P
for i in 1 2 3; do for w in read fsync direct; do sync; echo 3 > /proc/sys/vm/drop_caches; python3 -c pass
  sh -c "echo \$\$ > /sys/fs/cgroup/slow/cgroup.procs; exec python3 /w.py $w" & p=$!; sleep 1.5; s=$(ps -o stat= -p $p); a=$(date +%s%N); kill -9 $p; { wait $p; c=$?; } 2>/dev/null; echo "$w: state $s, exit $c, $(( ($(date +%s%N) - a) / 100000000 )) tenths of a second after KILL"; sleep 1; done; done

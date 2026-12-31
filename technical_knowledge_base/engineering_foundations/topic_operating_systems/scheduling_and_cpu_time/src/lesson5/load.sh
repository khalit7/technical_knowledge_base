# runs in the virtual machine (4 CPUs, its own kernel). $1: busy (three endless loops) or disk (three programs that read from a disk slowed down to 64 KiB per second, past the page cache)
echo "kernel $(uname -r), $(nproc) CPUs, three programs: $1"
grep -q cgroup2 /proc/mounts || mount -t cgroup2 none /sys/fs/cgroup; echo +io > /sys/fs/cgroup/cgroup.subtree_control; mkdir -p /sys/fs/cgroup/slow
echo "$(cat /sys/block/vdb/dev) rbps=65536" > /sys/fs/cgroup/slow/io.max
P=
for i in 1 2 3; do
  if [ $1 = busy ]; then python3 -c 'while True: pass' &
  else sh -c "echo \$\$ > /sys/fs/cgroup/slow/cgroup.procs; exec dd if=/dev/vdb of=/dev/null iflag=direct bs=64K skip=$((i * 1000)) status=none" & fi; P="$P $!"
done
cpu() { awk '/^cpu /{print $2 + $3 + $4 + $7 + $8, $2 + $3 + $4 + $5 + $6 + $7 + $8}' /proc/stat; }
for s in 0 60 120 180 240; do
  set -- $1 $(cpu); [ $s = 0 ] || echo "at $s s: load $(cat /proc/loadavg)  CPUs busy $(awk "BEGIN{printf \"%.1f\", 100 * ($2 - $u) / ($3 - $t)}")%  states $(for p in $P; do cut -d' ' -f3 /proc/$p/stat; done | tr '\n' ' ')"
  u=$2; t=$3; [ $s = 240 ] || sleep 60
done
kill -9 $P

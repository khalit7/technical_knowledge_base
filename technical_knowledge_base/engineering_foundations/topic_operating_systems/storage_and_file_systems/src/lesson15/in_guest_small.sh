# the same, in a virtual machine with 1 GB of memory, so that the limits come early
. ./setup.sh
echo "=== room"; python3 -c "import os; open('big.bin','wb').write(os.urandom(102_400_000))"; sync
for m in 140 115 108 90 70 40; do for o in ordered shuffled; do forget; echo ${m}000000 > /sys/fs/cgroup/room/memory.max; in_group room python3 room.py $o; done; done
rm big.bin; forget
echo "=== memory"; grep -E "^MemTotal|^MemFree|^MemAvail|^.nactive.file|^Active.file" /proc/meminfo; awk '/protection|high /{print}' /proc/zoneinfo | head -12
[ "$1" = room ] && exit
echo "=== limits"; grep -E '^nr_dirty.*threshold' /proc/vmstat; sysctl vm.dirty_ratio vm.dirty_background_ratio vm.dirty_expire_centisecs vm.dirty_writeback_centisecs
for i in 1 2 3; do echo "=== pieces$i"; TIMEFORMAT='sync %R s'; slow python3 pieces.py 40; time sync; rm big_save.bin; sync; sleep 1; done

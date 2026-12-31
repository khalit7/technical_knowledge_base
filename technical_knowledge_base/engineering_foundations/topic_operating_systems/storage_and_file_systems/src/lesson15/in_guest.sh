# runs as root in a virtual machine (kernel 6.12) with a disk of its own, /dev/vdb. Only there is the kernel told to forget its copies of files, and only there is a disk made slow.
. ./setup.sh
one() { sync; dd if=data.bin iflag=nocache count=0 2>/dev/null; }
warm() { python3 epochs.py > /dev/null; }
echo "=== guest"; uname -r; echo "read ahead $(cat /sys/block/vdb/queue/read_ahead_kb) kB; lru_gen $(cat /sys/kernel/mm/lru_gen/enabled); limits $(cat /sys/fs/cgroup/slow/io.max)"; grep vdb /proc/mounts; filefrag data.bin
warm; echo "=== epochs"; for i in 1 2 3; do one; slow python3 epochs.py; done; echo "=== again"; slow python3 epochs.py
echo "=== unlimited"; for i in 1 2 3; do one; python3 epochs.py; done
echo "=== order"; for o in 'in order' shuffled; do for i in 1 2 3; do forget; python3 order.py "$o"; done; done
echo "=== order_slow"; TIMEFORMAT='%R s, on the CPU %U + %S'; for o in 'in order' shuffled; do for i in 1 2 3; do one; time slow python3 order.py "$o"; done; done
echo "=== state"; one; python3 state.py
echo "=== windows"; forget; in_group watch python3 windows.py > /tmp/w.txt; cat /tmp/w.txt
echo "=== files"; python3 files.py make; sync; for i in 1 2 3; do for k in one_file ten_shards many_files; do forget; umount /mnt/d 2>/dev/null; python3 files.py read $k shuffled; done; done
du -s -B1 data.bin shards rows; ls -ld rows | awk '{print "the folder rows itself:", $5, "bytes"}'
echo "=== files_slow"; for k in one_file ten_shards many_files; do forget; time slow python3 files.py read $k shuffled; done
echo "=== direct"; forget; NO_COLOR=1 python3 direct.py
echo "=== late"; for i in 1 2 3; do python3 late.py; rm late.bin; sleep 2; done

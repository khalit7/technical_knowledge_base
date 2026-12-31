# runs as root in a virtual machine (kernel 6.12) with a disk of its own, /dev/vdb: only there may the kernel be told to forget its copies of files
mkfs.ext4 -q /dev/vdb; mkdir -p /mnt/d; mount /dev/vdb /mnt/d; cp *.py /mnt/d; cd /mnt/d; export PYTHONDONTWRITEBYTECODE=1 NUMPY_MADVISE_HUGEPAGE=0
forget() { sync; echo 3 > /proc/sys/vm/drop_caches; }
echo "=== guest"; uname -r; echo "read ahead $(cat /sys/block/vdb/queue/read_ahead_kb) kB, fault around $(cat /sys/kernel/debug/fault_around_bytes) bytes"
echo "=== torch_faults"; for i in 1 2 3; do forget; python3 torch_faults.py; python3 torch_faults.py; done
head -c 409600000 /dev/urandom > big.bin
echo "=== rows"; for w in 1 1000; do for h in map told read; do for i in 1 2 3; do forget; python3 rows.py $h $w; done; done; done

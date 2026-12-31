# runs in the lab's virtual machine (Linux 6.12, 4 CPUs): collector.py with up to 10,000 connections, and what the kernel looks at (bpftrace)
ulimit -n 30000; export PYTHONDONTWRITEBYTECODE=1
for i in 1 2 3; do for m in threads loop; do for n in 100 10000; do echo "=== $m $n none $i"; python3 collector.py $m $n; done; done
for s in here thread process; do echo "=== loop 10000 $s $i"; python3 collector.py loop 10000 $s; done; echo "=== threads 10000 here $i"; python3 collector.py threads 10000 here; done
for n in 10 100 1000 10000; do for m in poll epoll; do echo "=== walk $m $n"; bpftrace -c "python3 walk.py $m $n" -e 'kprobe:pipe_poll /pid == cpid/ { @looks = count(); }' 2>&1 | grep looks; done
echo "=== register epoll $n"; bpftrace -c "python3 walk.py epoll $n only" -e 'kprobe:pipe_poll /pid == cpid/ { @looks = count(); }' 2>&1 | grep looks; done
echo "=== select"; python3 walk.py select 400 && echo "400 pipes: fine"; python3 walk.py select 600 2>&1 | tail -1
echo "=== file"; head -c 100000000 /dev/zero > /var/tmp/big; sync; echo 3 > /proc/sys/vm/drop_caches; python3 read_file.py /var/tmp/big; echo again; python3 read_file.py /var/tmp/big
echo "=== guest uring"; gcc -O2 -Wall -o /tmp/ask uring_ask.c -luring; /tmp/ask; gcc -O2 -o /tmp/r uring_read.c -luring; head -c 67108864 /dev/urandom > /var/tmp/f; cat /var/tmp/f > /dev/null
strace -f -c /tmp/r /var/tmp/f pread 2>&1 | grep -E 'pread|blocks'; strace -f -c /tmp/r /var/tmp/f uring 32 2>&1 | grep -E 'io_uring|blocks'; sysctl kernel.io_uring_disabled
echo "=== end"

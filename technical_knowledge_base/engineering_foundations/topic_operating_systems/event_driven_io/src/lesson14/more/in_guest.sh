# the runs of the expert review, in the lab's virtual machine: the GIL behind the helper-thread row (SW: Python's switch interval in seconds; cthread: a helper that gives up the GIL),
# where the threads sleep, the memory of a waiting thread, a poll that sleeps, a read that must not wait for the disk, io_uring's time
ulimit -n 30000; export PYTHONDONTWRITEBYTECODE=1 BPFTRACE_MAX_MAP_KEYS=60000; cd more
echo "=== gil"; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do python3 collector_traced.py loop 10000 thread | grep TRACE; [ $i -le 6 ] && for s in 0.0005 0.02; do SW=$s TH=0.0003 python3 collector_traced.py loop 10000 thread | grep TRACE; done; done
sed 's/range(1000):/range(9000):/' collector_traced.py > /tmp/c.py; for i in 1 2 3 4 5; do python3 /tmp/c.py loop 10000 cthread | grep TRACE; done
echo "=== sleeps"; for m in "threads 100" "threads 10000"; do echo "- $m"; bpftrace -c "python3 collector_traced.py $m" sw.bt 2>&1 | grep '^threads\|sleeps_in'; done
echo "=== memory"; for n in 1000 5000 10000; do python3 thread_memory.py $n; done
echo "=== pollsleep"; for m in poll epoll; do echo "$m, 1,000 pipes, 100 messages"; bpftrace -c "python3 pollsleep.py $m 1000" -e 'kprobe:pipe_poll /pid == cpid/ { @looks = count(); }' 2>&1 | grep looks; done
echo "=== coldfile"; head -c 100000000 /dev/zero > /var/tmp/big; sync; for i in 1 2 3 4 5 6 7 8; do echo 3 > /proc/sys/vm/drop_caches; python3 ../read_file.py /var/tmp/big; done; echo 3 > /proc/sys/vm/drop_caches; python3 nowait.py /var/tmp/big
echo "=== uringtime"; gcc -O2 -o /tmp/b uring_time.c -luring 2>/dev/null; head -c 67108864 /dev/urandom > /var/tmp/f; cat /var/tmp/f > /dev/null; for i in 1 2 3; do taskset -c 1 /tmp/b /var/tmp/f; done
echo "=== end"

# runs as root in the lab's virtual machine; blocks as in in_box.sh
gcc -O2 -Wall -o /tmp/wake wake.c || exit 1; uname -r | sed 's/^/kernel /;s/-.*//'
echo "=== guest_wake"; echo "- not asked"; for i in 1 2 3; do /tmp/wake 1 2 0.4; done; echo "- asked for 0.1 ms"; for i in 1 2 3; do /tmp/wake 1 2 0.4 100; done
echo "=== guest_realtime"; for i in 1 2 3; do echo "- ordinary"; python3 fifo.py 1 0; echo "- real-time"; python3 fifo.py 1 10; done
echo "=== guest_settings"; cat /proc/sys/kernel/sched_rt_period_us /proc/sys/kernel/sched_rt_runtime_us; for f in base_slice_ns fair_server/cpu1/runtime fair_server/cpu1/period; do echo "$f $(cat /sys/kernel/debug/sched/$f)"; done

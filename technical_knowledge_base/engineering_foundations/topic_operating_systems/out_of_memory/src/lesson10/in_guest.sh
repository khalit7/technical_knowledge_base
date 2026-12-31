# runs as root in a virtual machine (kernel 6.12): only there may a whole machine run out of memory, swap be switched on, or a kernel setting be changed. run.sh gives each part its own start and memory size.
echo never > /sys/kernel/mm/transparent_hugepage/enabled; export NUMPY_MADVISE_HUGEPAGE=0 NO_COLOR=1 PYTHONDONTWRITEBYTECODE=1
take() { ( [ -n "$G" ] && sh -c 'echo $PPID' > /sys/fs/cgroup/$G/cgroup.procs; exec python3 take.py $1 $2 $3 $4 ) & }
log() { dmesg --color=never | grep -E 'invoked oom|\[  pid|(trainer|worker|worker 0|worker 1|notebook)$|oom-kill:|Killed process|oom.group'; }
case $1 in
free)   # 2 GB of memory, a disk
  mkfs.ext4 -q /dev/vdb; mount /dev/vdb /mnt; head -c 1000000000 /dev/zero > /mnt/shard.bin; sync; echo 3 > /proc/sys/vm/drop_caches; sleep 1
  echo "=== free_start"; free --mega; cat /mnt/shard.bin > /dev/null
  echo "=== free_read"; free --mega; take trainer 1200 100 0; sleep 6
  echo "=== free_taken"; free --mega;;
stock)  # why available falls by less than the trainer takes: the empty frames that each CPU keeps ready are not counted as free
  mkfs.ext4 -q /dev/vdb; mount /dev/vdb /mnt; head -c 1000000000 /dev/zero > /mnt/shard.bin; sync; echo 3 > /proc/sys/vm/drop_caches; sleep 1; echo "=== stock"
  show() { free --mega | sed -n 2p; awk '$1=="count:"{s+=$2} END{printf "%s ready at the CPUs: %.0f MB\n", w, s*4096/1e6}' w="$1" /proc/zoneinfo; }
  cat /mnt/shard.bin > /dev/null; show read; take trainer 1200 100 0; sleep 6; show taken;;
kill)   # 1 GB, no swap; $2: what to add to the worker's score
  mkdir /sys/fs/cgroup/job; echo +memory > /sys/fs/cgroup/cgroup.subtree_control; mkdir -p /sys/fs/cgroup/job
  echo "=== kill_$2"; free --mega; G=job; take trainer 500 50 0; sleep 3; take worker 100 50 0; W=$!; sleep 2; echo $2 > /proc/$W/oom_score_adj; G=
  dmesg -C; take notebook 400 5 0.02; sleep 7; echo "--- the kernel's log"; log; echo "--- still there"; for p in $(pgrep -f take.py); do cat /proc/$p/comm; done
  echo "--- the job's group"; grep -E '^(oom|oom_kill) ' /sys/fs/cgroup/job/memory.events;;
group)  # a group with a limit of 400 MB, oom.group 0 and 1
  echo +memory > /sys/fs/cgroup/cgroup.subtree_control
  for g in 0 1; do echo "=== group_$g"; G=job$g; D=/sys/fs/cgroup/$G; mkdir $D; echo 400000000 > $D/memory.max; echo 0 > $D/memory.swap.max; echo $g > $D/memory.oom.group; dmesg -C
  take trainer 50 50 0; sleep 1; take worker_0 100 50 0; sleep 1; take worker_1 400 5 0.02; sleep 5
  dmesg --color=never | grep -E 'invoked oom|oom-kill:|Killed process|oom.group'; echo "--- still there"; for p in $(cat $D/cgroup.procs); do cat /proc/$p/comm; done; grep -E '^(oom|oom_kill) ' $D/memory.events; echo 1 > $D/cgroup.kill; sleep 1; done;;
swap)   # 1 GB, a disk for swap
  echo "=== no_swap"; free --mega; bash -c 'python3 passes.py 1000 4; echo "exit code $?"' 2>&1
  mkswap -q /dev/vdb; swapon /dev/vdb; echo "=== swap_free"; free --mega; cat /proc/sys/vm/swappiness /proc/sys/vm/page-cluster
  io() { awk '/^pswpin|^pswpout/{print $1, $2 * 4096}' /proc/vmstat; }
  for s in 600 1000; do for i in 1 2 3; do echo "=== swap_${s}_$i"; io; python3 passes.py $s 4; io; done; done
  echo "=== swap_watch"; python3 passes.py 1000 12 > /dev/null & sleep 5; vmstat -S m 1 5; grep -E 'VmRSS|VmSwap' /proc/$!/status; cat /proc/pressure/memory; wait;;
strict) # 1 GB, overcommit mode 2
  echo "=== strict"; echo 2 > /proc/sys/vm/overcommit_memory; grep -i commit /proc/meminfo; python3 keeps_all.py 2>&1 | grep -v '^  '; dmesg --color=never | grep -c 'Killed process'
  echo 1 > /proc/sys/vm/overcommit_memory; echo "=== always"; python3 -c 'import numpy as np; a = np.zeros(1_000_000_000_000, dtype=np.uint8); print(len(a))';;
esac

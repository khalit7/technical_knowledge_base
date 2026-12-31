# runs in the lab's container (the PC's kernel 6.8); run.sh calls it once for each part, with that part's memory limit, and keeps the output as out/<part>.txt
cp *.py *.sh /tmp; cd /tmp
case $1 in
free) free --mega;;
job) bash job.sh 2>&1; cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.peak;;
who) for i in 1 2 3; do python3 who.py; done;;
way) python3 gives_way.py; echo "exit code $?"; ls -l /dev/shm | awk '/batch/{print $5, $9}'; grep -E '^(max|oom|oom_kill) ' /sys/fs/cgroup/memory.events; grep -E '^(anon|file|shmem) ' /sys/fs/cgroup/memory.stat;;
promises) python3 promises.py; python3 -c 'import numpy as np; np.zeros(1_000_000_000_000, dtype=np.uint8)' 2>&1 | tail -1; cat /proc/sys/vm/overcommit_memory;;
kills) bash two_kills.sh 2>&1;;
workers) python3 workers_cache.py 2>&1 | tail -4; grep -E '^(oom|oom_kill) ' /sys/fs/cgroup/memory.events;;
item|sum|buffer) python3 evaluate.py $1;;
again) python3 again.py;;
gaps) python3 gaps.py buffer;;
own_pieces) MALLOC_MMAP_THRESHOLD_=65536 python3 evaluate.py sum;;
versions) uname -r | cut -d- -f1; python3 -V; python3 -c 'import numpy, torch; print("numpy", numpy.__version__, "torch", torch.__version__)'; free --version;;
esac

#!/bin/bash
# bash lesson21/run.sh [name ...]   The runs of lesson 21: five broken jobs, the same jobs repaired, and a healthy one for comparison.
# Everything runs in the lab's container (box: this PC's kernel, memory, CPU, process and time limits, no network). Output goes to lesson21/out/.
# The page prints the plain docker commands; "box" adds only stricter limits.
cd "$(dirname "$0")" || exit 1; H=$PWD; BOX=$HOME/kb_data/os/lab/box; O=out
SCR=$HOME/kb_data/os/review_work/l21/work; mkdir -p "$SCR"; cp ./*.py cases/*.py ../../../src/world/job/*.py "$SCR"/; cd "$SCR" || exit 1
keep() { sed -e 's/\x1b\[[0-9;]*m//g' -e "s#$HOME#~#g" -e "s#$(hostname)#pc#g" -e '/kb_data.os.lab.box: line/d' > "$H/$O/$1.txt"; echo "== $1"; cat "$H/$O/$1.txt"; }
all="load slow slow_look killed killed_right killed_grow stuck stuck_look stuck_right lost lost_events lost_count batch batch_count batch_look batch_right healthy threads typed after case_memerr case_cpu case_starve case_pids spy codes"
for n in ${@:-$all}; do
 name=os-l21-$n
 case $n in
 load) { uname -r | cut -d- -f1; cut -d' ' -f1-3 /proc/loadavg; } ;;
 slow) for i in 1 2 3 4 5 6 7; do echo "start $i"; $BOX -n $name -c 2 -- sh -c 'python3 steps.py; grep nr_ /sys/fs/cgroup/cpu.stat; echo "with OMP_NUM_THREADS=2"; OMP_NUM_THREADS=2 python3 steps.py'; $BOX -n $name -c 2 -- sh -c 'OMP_NUM_THREADS=2 python3 steps.py >/dev/null; echo "cpu.stat with 2 threads"; grep nr_ /sys/fs/cgroup/cpu.stat'; done 2>&1 ;;
 slow_look) $BOX -n $name -c 2 -t 40 -- sh -c 'python3 steps.py; true' >/dev/null 2>&1 & sleep 4.5; docker exec $name sh -c 'ps -L -C python3 -o stat= | sort | uniq -c; echo; ps -L -C python3 -o tid,stat,time; echo; cut -d" " -f1 /proc/loadavg'; top -bn2 -d1 | grep '%Cpu' | tail -1; wait ;;
 killed) $BOX -n $name -m 1000m -t 120 -- sh -c 'python3 epochs.py; echo "exit code $?"; grep oom /sys/fs/cgroup/memory.events' 2>&1 ;;
 killed_right) $BOX -n $name -m 1000m -t 120 -- sh -c 'python3 epochs_right.py; echo "exit code $?"; grep oom /sys/fs/cgroup/memory.events' 2>&1 ;;
 killed_grow) for p in epochs epochs_right; do echo "-- $p.py"; $BOX -n $name -m 3g -t 120 -- python3 own_memory.py $p.py; done 2>&1 ;;
 stuck) $BOX -n $name -t 60 -- timeout 30 python3 two_workers.py 2>&1; echo "nothing was printed in 30 s" ;;
 stuck_look) $BOX -n $name -t 40 -x --cap-add=SYS_PTRACE -- sh -c 'python3 two_workers.py; true' >/dev/null 2>&1 & sleep 5; docker exec $name sh -c 'ps -C python3 -o pid,ppid,stat,time,wchan:20,args; echo; W=$(pgrep -P $(pgrep -o -x python3) | head -1); echo "worker 0 is $W"; for k in 1 2; do cat /proc/$W/schedstat; sleep 5; done; echo; for p in $(pgrep -o -x python3) $W; do py-spy dump --pid $p; echo; done'; docker rm -f $name >/dev/null; wait ;;
 stuck_right) $BOX -n $name -t 20 -- python3 two_workers_right.py 2>&1 ;;
 lost) $BOX -n $name -t 60 -- sh -c 'cd /tmp; for i in 1 2 3 4 5 6 7 8 9; do rm -f ckpt.pt; timeout -s KILL 6 python3 /work/job.py > log 2>&1; echo "exit code $?"; tail -2 log; ls -l ckpt.pt | cut -d" " -f5-; [ $(stat -c %s ckpt.pt) = 100003221 ] && continue; python3 /work/job.py; echo "exit code $?"; exit; done' 2>&1 ;;
 lost_events) $BOX -n $name -t 60 -- sh -c 'cd /tmp; timeout -s KILL 6 python3 /work/job.py > log 2>&1; echo "exit code $?"; grep oom /sys/fs/cgroup/memory.events' 2>&1 ;;
 lost_count) for p in job job_right; do echo "-- $p.py, killed 20 times"; $BOX -n $name -t 280 -c 4 -- python3 kill_twenty.py $p.py; done 2>&1 ;;
 batch) $BOX -n $name -- sh -c 'python3 first_batch.py; echo "exit code $?"' 2>&1 ;;
 batch_count) for i in 1 2 3 4 5 6 7 8 9 10 11 12; do echo "start $i: $($BOX -n $name -- python3 first_batch.py 2>/dev/null | grep -c 'a batch') batches arrived"; done
   $BOX -n $name -x --shm-size=1g -- sh -c 'python3 first_batch.py >/tmp/o & m=0; while kill -0 $! 2>/dev/null; do u=$(df -B1 --output=used /dev/shm | tail -1); [ $u -gt $m ] && m=$u; sleep 0.005; done; echo "with 1g: most in use $m bytes"; grep -c batch /tmp/o' 2>&1 ;;
 batch_look) $BOX -n $name -- df -h / /dev/shm 2>&1; $BOX -n $name -x --shm-size=1g -- df -h /dev/shm 2>&1 ;;
 batch_right) $BOX -n $name -x --shm-size=1g -- sh -c 'python3 first_batch.py; echo "exit code $?"' 2>&1 ;;
 threads) $BOX -n $name -- python3 -c 'import os, torch; L = lambda: sorted(map(int, os.listdir("/proc/self/task"))); print("imported", L()); torch.set_num_threads(2); print("set_num_threads(2)", L()); torch.randn(256, 256) @ torch.randn(256, 256); print("first product", L())' 2>&1 ;;
# the commands of the page, typed into real terminals (script gives docker exec -it a terminal). The lab starts the container, because "box" has no -it; a sleep stands for the first shell.
 typed) two() { $BOX -n $name -t 60 $1 -- sleep 55 >/dev/null 2>&1 & sleep 2; (eval "$2"; echo exit) | script -qec "docker exec -it $name sh" /dev/null | tr -d '\r' | grep -v '^$' & sleep ${4:-0}; [ -n "$3" ] && (sleep 1; eval "$3"; echo exit) | script -qec "docker exec -it $name sh" /dev/null | tr -d '\r' | sed 's/^/   second terminal: /'; wait %2; docker rm -f $name >/dev/null; wait; }
   echo "== slow"; two "-c 2" 'echo "python3 steps.py"; sleep 7; echo "grep nr_ /sys/fs/cgroup/cpu.stat"; sleep 1' 'echo "ps -L -C python3 -o stat= | sort | uniq -c"; sleep 1' 2
   echo "== killed"; two "-m 1000m" 'echo "python3 epochs.py"; sleep 25; echo "echo \$?"; echo "grep oom /sys/fs/cgroup/memory.events"; sleep 1' ''
   echo "== stuck"; two "-x --cap-add=SYS_PTRACE" 'echo "python3 two_workers.py"; sleep 14; printf "\003"; sleep 1' 'echo "ps -C python3 -o pid,ppid,stat,time,wchan:20,args"; sleep 1; echo "W=\$(pgrep -P \$(pgrep -o -x python3) | head -1); cat /proc/\$W/schedstat"; sleep 1; echo "py-spy dump --pid \$W | head -5"; sleep 2' 3
   echo "== lost"; two "" 'echo "cd /tmp; cp /work/job.py ."; echo "timeout -s KILL 6 python3 job.py"; sleep 8; echo "echo \$?"; echo "ls -l ckpt.pt"; sleep 1' ''
   echo "== container"; two "" 'echo "python3 first_batch.py"; sleep 8; echo "echo \$?"; echo "df -h / /dev/shm"; sleep 1' '' ;;
 after) for j in "1000m epochs.py" "2g first_batch.py"; do set -- $j; echo "-- $2 as the container's main process, limit $1"; $BOX -n $name -m $1 -- python3 $2 >/dev/null 2>&1 & until docker inspect $name >/dev/null 2>&1; do sleep .1; done; docker wait $name | sed 's/^/docker wait: /' &
   while x=$(docker inspect -f '{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}' $name 2>/dev/null); do case $x in exited*) echo "docker inspect: $x"; docker exec $name cat /sys/fs/cgroup/memory.events 2>&1 | head -1; break;; esac; done; wait; done ;;
 healthy) $BOX -n $name -c 4 -m 2g -t 60 -x --cap-add=SYS_PTRACE -- sh -c 'mkdir /tmp/job; python3 make_data.py /tmp/job/data.bin; python3 train.py 2000000 2 /tmp/job >/tmp/log 2>&1; echo "exit code $?"' > healthy.end 2>&1 & sleep 14
   docker exec $name sh -c 'T=$(pgrep -f "^python3 train.py" | head -1); echo "trainer $T"; echo "# 1"; ps -L -o tid,stat,time,wchan:20,comm -p $T; sleep 10; ps -L -o tid,stat,time,wchan:20,comm -p $T; echo "# all"; ps -eo pid,ppid,stat,time,wchan:20,args; echo "# 2"; cd /sys/fs/cgroup; cat cpu.max memory.max pids.max; grep nr_ cpu.stat; sleep 10; grep nr_ cpu.stat; grep oom memory.events; cat pids.events; echo "# 3"; grep -E "^(Rss|Pss|Private)" /proc/$T/smaps_rollup; cat memory.current; grep -E "^(anon|file|shmem) " memory.stat; echo "# 4"; ls -l /proc/$T/fd | cut -d" " -f9-; echo "# 5"; kill -TERM $T; sleep 2' ; wait; cat healthy.end ;;
# the six cases of the former Debug lab that no lesson had taken
 case_memerr) $BOX -n $name -m 2g -t 60 -- sh -c 'cat /proc/sys/vm/overcommit_memory; for g in 12 40 1024; do echo "np.zeros, $g GiB"; python3 -c "import numpy as np; a = np.zeros($g << 30, dtype=np.uint8); print(\"granted\"); print(*[l for l in open(\"/proc/self/status\") if l.startswith((\"VmSize\", \"VmRSS\"))], sep=\"\", end=\"\")" 2>&1 | tail -3; done; echo "with ulimit -v 8388608 (8 GiB of addresses), 12 GiB"; ulimit -v 8388608; python3 -c "x = bytearray(12 << 30)" 2>&1 | tail -1; OPENBLAS_NUM_THREADS=1 python3 -c "import numpy as np; x = np.ones(12 << 30, dtype=np.uint8)" 2>&1 | tail -1; python3 -c "import torch; x = torch.empty(12 << 30, dtype=torch.uint8)" 2>&1 | tail -1' 2>&1 ;;
 case_cpu) for i in 1 2 3; do echo "start $i"; for q in "2 2" "0.5 2" "1 0" "1 1"; do set -- $q; echo "-- --cpus $1, threads $2 (0: PyTorch chooses)"; $BOX -n $name -c $1 -t 200 -- python3 cpu.py $2 20; done; done 2>&1 ;;
 case_starve) for i in 1 2 3; do echo "start $i"; $BOX -n $name -c 2 -t 100 -- sh -c 'for w in 0 1 2 4; do python3 starve.py $w 60; done'; done 2>&1; $BOX -n $name -c 2 -t 30 -x --cap-add=SYS_PTRACE -- sh -c 'python3 starve.py 0 2000 & sleep 6; py-spy dump --pid $! | head -12; kill $!' 2>&1 ;;
 case_pids) $BOX -n $name -p 24 -t 60 -- sh -c 'mkdir /tmp/job; python3 make_data.py /tmp/job/data.bin; cat /sys/fs/cgroup/pids.max; python3 train.py 5000000 2 /tmp/job >/tmp/log 2>&1 & sleep 9; cat /sys/fs/cgroup/pids.current; for p in $(pgrep -f "^python3 train.py"); do echo process $p has $(ls /proc/$p/task | wc -l) threads; done; pkill -KILL -f train.py; sleep 1; echo "-- 16 workers"; python3 train.py 5 16 /tmp/job 2>&1 | grep -E "Error|os.fork"; grep max /sys/fs/cgroup/pids.events' 2>&1
   for w in 2 8 16; do $BOX -n $name -p 200 -t 40 -- sh -c "mkdir /tmp/job; python3 make_data.py /tmp/job/data.bin; python3 train.py 5000000 $w /tmp/job >/tmp/log 2>&1 & sleep 6; for k in \$(seq 60); do echo \$(for p in \$(pgrep -f '^python3 train.py'); do ls /proc/\$p/task 2>/dev/null | wc -l; done | sort -rn); sleep .1; done | awk '{s=0; for (i=1; i<=NF; i++) s+=\$i; if (s>m) {m=s; l=\$0}} END {print \"limit 200, $w workers: most threads\", m, \"=\", l}'" 2>&1; done
   for w in 2 3 4 5 16; do for o in "" 1; do $BOX -n $name -p 24 -t 40 ${o:+-x --env=OMP_NUM_THREADS=1} -- sh -c "mkdir /tmp/job; python3 make_data.py /tmp/job/data.bin; python3 train.py 200 $w /tmp/job >/tmp/log 2>&1; echo \"limit 24, $w workers, OMP_NUM_THREADS '$o': exit code \$? \$(grep Error /tmp/log | tail -1)\"" 2>&1; done; done ;;
 spy) $BOX -n $name -c 2 -t 60 -x --cap-add=SYS_PTRACE -- sh -c 'python3 starve.py 0 3000 & sleep 5; for i in $(seq 40); do py-spy dump --pid $! | grep -o "starve.py:[0-9]*" | tr "\n" " "; echo; sleep .13; done | sort | uniq -c | sort -rn; kill $!' 2>&1 ;;
 codes) $BOX -n $name -- sh -c 'python3 -c "import os; os.abort()"; echo "os.abort: $?"; echo hi > /tmp/f; /tmp/f; echo "no right to execute: $?"; python3 -c "import sys; sys.exit(-1)"; echo "sys.exit(-1): $?"' 2>&1 ;;
 *) echo "no run $n"; continue ;;
 esac | keep $n
done
rm -rf "$SCR"

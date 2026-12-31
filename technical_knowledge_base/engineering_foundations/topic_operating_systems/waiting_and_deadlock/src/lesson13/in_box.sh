# runs inside the lab's container, started by run.sh
export PYTHONDONTWRITEBYTECODE=1
three() { for i in 1 2 3; do "$@"; done; }
look() { ps -L -o tid,stat,wchan:20 -p $1; cat /proc/$1/task/*/schedstat; }
if [ "$1" = 1 ]; then
echo "=== job_hang"; python3 job.py > /tmp/job.txt & p=$!; sleep 5; echo "- number $p"; look $p; sleep 60; echo "- 60 seconds later"; look $p; echo "- py-spy"; py-spy dump --pid $p; kill $p; wait $p 2> /dev/null
echo "=== job"; for i in 1 2 3 4 5; do timeout 5 python3 -u job.py > /tmp/j$i; echo "exit $?, $(grep -c '^step' /tmp/j$i) steps, last line: $(tail -1 /tmp/j$i)"; done; echo "- the first start"; cat /tmp/j1
for f in job_limit; do echo "=== $f"; timeout 30 python3 -u $f.py > /tmp/o; echo "exit $?, $(grep -c '^step' /tmp/o) steps"; grep -v '^step' /tmp/o; echo "- whole"; cat /tmp/o; done
echo "=== job_watch"; timeout 30 python3 -u job_watch.py > /tmp/o 2> /tmp/e; echo "exit $?"; cat /tmp/e
for f in ask ask_nap told; do echo "=== $f"; three python3 $f.py; done
echo "=== lost"; python3 lost.py; echo "=== natural"; three python3 natural.py
echo "=== if_wait"; for i in 1 2 3 4 5; do timeout 20 python3 if_wait.py 2>&1 | tail -4; done
echo "=== while_wait"; sed 's/if not queue: .*/while not queue:/' if_wait.py > /tmp/while_wait.py; for i in 1 2 3 4 5; do timeout 20 python3 /tmp/while_wait.py; echo "exit $?"; done
echo "=== prefetch"; three python3 prefetch.py; echo "=== ready_made"; three python3 ready_made.py
echo "=== dead_loader"; timeout 5 python3 -u dead_loader.py 2>&1; echo "exit $?"
echo "=== one_bell"; three timeout 30 python3 one_bell.py; three timeout 30 python3 one_bell.py all
elif [ "$1" = 3 ]; then
for f in job_order job_apart job_one; do echo "=== $f"; for i in 1 2 3 4 5; do timeout 30 python3 -u $f.py > /tmp/o; echo "exit $?, $(grep -c '^step' /tmp/o) steps, $(grep -c '^... saved' /tmp/o) saved"; done; done
echo "=== two_queues"; for i in 1 2 3 4 5; do python3 two_queues.py; done
echo "=== safe_loader"; timeout 5 python3 safe_loader.py 2>&1; echo "exit $?"
echo "=== dead_look"; python3 dead_loader.py 2> /dev/null & p=$!; sleep 2; look $p; py-spy dump --pid $p; kill $p; wait 2> /dev/null
echo "=== fork_after"; python3 fork_after.py 2> /dev/null & p=$!; while ! pgrep -P $p > /dev/null; do sleep 0.2; done; sleep 1.5; gdb -p $(pgrep -P $p) -batch -ex "bt 4" 2>&1 | grep "^#" | cut -c1-120; wait
else
echo "=== slots"; for n in 6 2 1; do python3 slots.py $n; done
echo "=== twice"; python3 twice.py
echo "=== fork_lock"; for m in fork spawn forkserver; do echo "- $m"; timeout 30 python3 fork_lock.py $m; done
echo "=== fork_warn"; python3 -W default fork_lock.py fork 2>&1 | grep -A1 Warning
echo "=== loader_lock"; for m in fork spawn forkserver; do echo "- $m"; timeout 60 python3 loader_lock.py $m 2>&1 | tail -4; done
echo "=== loader_fork10"; for i in 1 2 3 4 5 6 7 8 9 10; do timeout 60 python3 loader_lock.py fork 2>&1 | tail -1; done
echo "=== loader_look"; sed 's/ timeout=5,//' loader_lock.py > /tmp/loader_lock.py; python3 /tmp/loader_lock.py fork & p=$!; sleep 8; ps -L -o pid,ppid,tid,stat,wchan:20,args -p $p --ppid $p; for q in $(pgrep -P $p) $p; do echo "- $q"; py-spy dump --pid $q; done; pkill -9 -P $p; kill -9 $p; wait 2> /dev/null
echo "=== waits"; python3 waits.py
echo "=== gdb"; gcc -O2 -Wall -g -pthread -o /tmp/two two.c && { /tmp/two & p=$!; sleep 1; gdb -p $p -batch -ex "thread apply all bt" 2>&1 | grep -A9 '^Thread'; kill $p; }
echo "=== versions"; uname -r | cut -d- -f1; python3 -V; python3 -c "import torch; print('torch', torch.__version__)"; py-spy --version; gdb --version | head -1; ldd --version | head -1
fi
echo "=== end"

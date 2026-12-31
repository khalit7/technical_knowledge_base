# the second set of runs (round 1 of the review), started by run.sh 4, 5 and 6
export PYTHONDONTWRITEBYTECODE=1
if [ "$1" = 4 ]; then
echo "=== rare"; for i in 1 2; do for k in 1 2 3 4; do python3 rare.py 0.003 & done; wait; done
echo "=== wait_long"; for m in sleep py; do for i in 1 2 3; do python3 wait_long.py $m 100 15; done; done
P=$(ls -d /work/pys/cpython-3.12.*/bin/python3.12 2> /dev/null | head -1); [ -n "$P" ] && for i in 1 2 3; do $P -c "import sys; print(sys.version.split()[0], end=' ')"; $P wait_long.py sleep 60 12; done
echo "=== save_steps"; for i in 1 2 3; do timeout 60 python3 -u job_order.py > /tmp/o; echo "saved after steps" $(awk '/^step/{s=$2} /saving/{print s}' /tmp/o); done
elif [ "$1" = 5 ]; then
echo "=== early"; for c in early plain fs_none fs_preload; do for i in 1 2 3; do timeout 40 python3 early.py $c 2>&1 | grep "^$c"; done; done
echo "=== helper_main"; for p in python3 $(ls -d /work/pys/cpython-3.13.*/bin/python3.13 2> /dev/null | head -1); do for i in 1 2; do timeout 30 $p helper_main.py 2>&1 | tail -1; done; done
echo "=== look_twice"; sed 's/ timeout=5,//' loader_lock.py > /tmp/loader_lock.py; python3 /tmp/loader_lock.py fork & p=$!; sleep 6; for k in 1 2; do echo "trainer $(cat /proc/$p/task/$p/schedstat)"; for q in $(pgrep -P $p); do echo "worker $(cat /proc/$q/schedstat)"; done; sleep 20; done; pkill -9 -P $p; kill -9 $p; wait 2> /dev/null
echo "=== ps_dash"; python3 -c "while True: pass" & p=$!; sleep .5; ps -L -o tid,stat,wchan:20 -p $p; cat /proc/$p/wchan; echo; kill $p; wait 2> /dev/null
echo "=== slow_net"; python3 -c "
import os, socket, time
s = socket.create_server(('127.0.0.1', 0)); c = socket.create_connection(s.getsockname()); a, _ = s.accept()
if os.fork() == 0:
    while True: time.sleep(1); a.send(b'x')
while True: c.recv(1)" & p=$!; sleep 2; for k in 1 2; do ps -o stat,wchan:20 -p $p | tail -1; cat /proc/$p/schedstat; sleep 10; done; pkill -9 -P $p; kill -9 $p 2> /dev/null
elif [ "$1" = 6 ]; then
echo "=== rare2"; for i in 1 2; do for k in 1 2 3 4; do python3 rare.py 0.003 & done; wait; done
echo "=== slow_disk"; python3 -c "
import mmap, os, time
f = os.open('/tmp/x', os.O_CREAT | os.O_RDWR); os.write(f, b'x' * (1 << 26)); os.fsync(f); os.close(f)
f = os.open('/tmp/x', os.O_RDONLY | os.O_DIRECT); m = mmap.mmap(-1, 1 << 20); t = time.time()
while time.time() - t < 4:
    os.lseek(f, 0, 0)
    for i in range(64): os.readv(f, [m])" & p=$!; sleep 1.5; grep ^read_bytes /proc/$p/io; for i in $(seq 200); do echo $(cut -d' ' -f3 /proc/$p/stat) $(cat /proc/$p/wchan); done | sort | uniq -c; grep ^read_bytes /proc/$p/io; wait
echo "=== faulthandler_buffer"; for u in "" -u; do python3 $u -c "
import faulthandler, time
faulthandler.dump_traceback_later(1, exit=True); print('step 1'); time.sleep(5)" 2> /dev/null | wc -c; done
fi
echo "=== end"

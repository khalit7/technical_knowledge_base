# runs inside the container as process number 1's child; every block begins with a line "=== name", run.sh cuts the output there
cp *.py *.c /tmp; cd /tmp; S() { echo "=== $1"; }; TT() { script -qc "$1" /dev/null | tr -d "\r"; }   # TT: on a terminal, so that the lines come in the order a reader sees
S versions; uname -r | cut -d- -f1; python3 --version; bash --version | head -1; ldd --version | head -1; strace --version | head -1; python3 -c 'import torch;print("torch",torch.__version__)'
S twice; TT "python3 twice.py"; S twice20; for i in $(seq 20); do python3 twice.py | tr '\n' ' '; echo; done | sort | uniq -c
S look; python3 look.py; python3 look.py; S fork; TT "python3 fork.py"; S two_workers; python3 two_workers.py
S fork_go_on; sed 's/^        os._exit(0)$//' two_workers.py > go.py; python3 go.py 2>/dev/null | sort | uniq -c
S four; python3 -c 'import os
os.fork(); os.fork(); print("hello")'
S start_line_file; python3 start_line.py > log.txt; sleep .3; cat log.txt; S start_line_screen; script -qc "python3 start_line.py" /dev/null; sleep .3
S start_line_cure; sed 's/starts")/starts", flush=True)/' start_line.py > cured.py; python3 cured.py > log.txt; sleep .3; cat log.txt
S become; python3 become.py; S become_wrong; python3 -c 'import os
os.execvp("trian", ["trian"])' 2>&1 | tail -1; S before_after; python3 before_after.py
S mini; python3 - <<'P'
import os, pty, time
p, fd = pty.fork()
if p == 0: os.environ["TERM"] = "dumb"; os.execvp("python3", ["python3", "mini.py"])
time.sleep(.5)
for l in ("echo hello", "uname -s", "cd /tmp"): os.write(fd, (l + "\n").encode()); time.sleep(.6)
os.write(fd, b"\x04"); time.sleep(.3); print(os.read(fd, 9999).decode().replace("\r", ""))
P
S mini_trace; printf 'uname -s\n' | strace -f -o t -e trace=clone,clone3,fork,vfork,execve,wait4,waitid,exit_group,write python3 mini.py >/dev/null 2>&1; cat t | cut -c1-170
S bash_trace; strace -f -o t -e trace=clone,clone3,fork,vfork,execve,wait4,exit_group,write bash -c 'uname -s; echo $?' ; cut -c1-170 t
S codes; for c in 'pass' '1/0' 'import sys; sys.exit(3)' 'import sys; sys.exit(256)' 'import os; os.kill(os.getpid(), 9)' 'import os; os.kill(os.getpid(), 15)'; do bash -c "python3 -c '$c'; echo \"shell \$?\"" 2>&1 | grep '^shell' | tr '\n' ' '; python3 - "$c" <<'P'
import subprocess, sys
r = subprocess.run(["python3", "-c", sys.argv[1]], capture_output=True); print("python", r.returncode, " <-", sys.argv[1])
P
done; bash -c 'trian; echo "shell $?"' 2>&1; bash -c '/etc/hostname; echo "shell $?"' 2>&1
S raw_status; python3 -c 'import os
for f in (lambda: os._exit(3), lambda: os.kill(os.getpid(), 9)):
    if os.fork() == 0: f()
    _, s = os.wait(); print(s, os.WIFEXITED(s), os.WIFSIGNALED(s), os.waitstatus_to_exitcode(s))'
S killed; bash -c 'python3 -c "import time; time.sleep(100)" & sleep .5; kill -9 $!; wait $!; echo $?' 2>/dev/null
S zombie; TT "python3 zombie.py"; S zombie_kill; python3 - <<'P'
import os, time
w = os.fork()
if w == 0: os._exit(3)
time.sleep(.3); st = lambda: [l.split(":")[1].strip() for l in open(f"/proc/{w}/status") if l.startswith(("State", "VmRSS"))]
print(st()); os.kill(w, 9); time.sleep(.3); print("after kill -9", st(), "exit code still", os.waitstatus_to_exitcode(os.wait()[1]))
P
S orphan; python3 orphan.py; sleep 1.5; S thread; python3 thread.py; S wait_c; gcc -O2 -Wall -o wait_c wait_c.c && ./wait_c
S default; python3 -c 'import multiprocessing as m; print(m.get_start_method())'
V() { sed "s/forkserver\")/$1\")/" workers.py > w.py; [ "$2" = preload ] || sed -i /preload/d w.py; }   # V <method> [preload]: workers.py with another method
S methods; for m in fork spawn forkserver "forkserver preload"; do echo "$m:"; V $m; python3 w.py; done
S methods_calls; for m in fork spawn forkserver "forkserver preload"; do V $m; for i in 1 2 3; do strace -f -qq -o t python3 w.py >/dev/null; python3 - "$m" <<'P'
import collections, re, sys
order = []; n = collections.Counter(); op = collections.Counter(); ex = collections.Counter(); par = {}; cmd = {}
for l in open("t"):
    p, r = l.split(None, 1)
    if p not in n: order.append(p)
    if re.match(r"[a-z_0-9]+\(", r): n[p] += 1; op[p] += r.startswith("openat(")
    if r.startswith("execve(") and " = -1" not in r: ex[p] += 1; cmd[p] = "resource_tracker" if "resource_tracker" in r else "forkserver" if "forkserver" in r else "spawn_main" if "spawn_main" in r else "python3 workers.py"
    m = re.match(r"(?:clone3?|v?fork)\(.*= (\d+)$", r) or re.match(r"<\.\.\. (?:clone3?|v?fork) resumed>.*= (\d+)$", r)
    if m: par[m[1]] = (p, "THREAD" in l)
print(sys.argv[1], "total", sum(n.values()), "| started programs", sum(ex.values()), "| files opened", sum(op.values()))
for p in order: print("   ", "thread of" if par.get(p, ("", 0))[1] else "child of ", order.index(par[p][0]) if p in par and par[p][0] in order else "-", "no", order.index(p), "calls", n[p], "openat", op[p], cmd.get(p, "(no new program)"))
P
done; done
S no_guard; python3 no_guard.py 2>&1 | tail -24
S fork_warning; python3 -W always -c 'import os, threading, time
threading.Thread(target=time.sleep, args=(1,)).start()
if os.fork() == 0: os._exit(0)
os.wait()' 2>&1 | sed 's/pid=[0-9]*/pid=.../'
S fork_threads; python3 fork_threads.py
S thread_same; python3 -c 'import os, threading
print("main thread:  process", os.getpid(), "thread", threading.get_native_id())
t = threading.Thread(target=lambda: print("second thread: process", os.getpid(), "thread", threading.get_native_id())); t.start(); t.join()'
S the_job; mkdir -p /tmp/job; python3 /job/make_data.py /tmp/job/data.bin >/dev/null; python3 /job/train.py 60000 >/dev/null 2>&1 & sleep 6; T=$(pgrep -f "job/train.py" | head -1)
for i in 1 2 3; do ps -o pid,ppid,nlwp,stat,comm --pid $T --ppid $T; sleep .13; done
kill -9 $T; sleep .5; echo "half a second after kill -9 of the trainer:"; ps -eo pid,ppid,stat,comm | grep -v " ps$\| bash$\| docker-init$\| sleep$\| grep$"; sleep 7; echo "seven seconds later:"; ps -eo pid,ppid,stat,comm | grep -v " ps$\| bash$\| docker-init$\| sleep$\| grep$"
S exec_word; bash -c 'echo "shell:  $$"; python3 -c "import os; print(\"python:\", os.getpid())"; echo end'; echo ---; bash -c 'echo "shell:  $$"; exec python3 -c "import os; print(\"python:\", os.getpid())"; echo end'
S cuda_text; grep -rn -A3 "Cannot re-initialize CUDA in forked" /opt/v/lib/python3.13/site-packages/torch/cuda/__init__.py
S run_line; python3 -c 'import subprocess
r = subprocess.run(["uname", "-s"])
print(r.returncode)'
S cd_program; command -v -p cd; ls /usr/bin/cd /bin/cd 2>&1
S sigchld_ign; python3 -c 'import os, signal, time
signal.signal(signal.SIGCHLD, signal.SIG_IGN)
p = os.fork()
if p == 0: os._exit(3)
time.sleep(.3); print("entry of the ended child there:", os.path.exists(f"/proc/{p}"))'
S torch_threads; python3 -c 'import torch
t = lambda: [l.split()[1] for l in open("/proc/self/status") if l.startswith("Threads")][0]
print("after import", t()); torch.randn(2000, 2000) @ torch.randn(2000, 2000); print("after one large product", t())'
S cfg; python3 cfg.py 2>/dev/null
S no_guard_loader; python3 no_guard_loader.py 2>&1 | grep -A3 -m1 '^ *RuntimeError'; python3 no_guard_loader.py >/dev/null 2>&1; echo "exit code $?"; python3 no_guard_loader.py 2>&1 | tail -1
S fork20; for i in $(seq 20); do TT "python3 fork.py" | head -1 | cut -d: -f1; done | sort | uniq -c
S twice_tty20; for i in $(seq 20); do TT "python3 twice.py" | tr '\n' ' '; echo; done | sort | uniq -c
S fork_after; for i in 1 2 3 4 5; do python3 -W ignore fork_after.py; done; echo "the worker asks for one thread:"; for i in 1 2 3 4 5; do python3 -W ignore fork_after.py one; done
S loader_after; python3 loader_after.py 2>&1; grep -n "set_num_threads" /opt/v/lib/python3.13/site-packages/torch/utils/data/_utils/worker.py
S warning_hidden; cat > wh.py <<'P'
import multiprocessing, threading, time
def work(): pass
if __name__ == "__main__":
    threading.Thread(target=time.sleep, args=(.5,)).start(); multiprocessing.get_context("fork").Process(target=work).start()
P
echo "as usual: $(python3 wh.py 2>&1 | grep -c Deprecation) warnings; with -W always: $(python3 -W always wh.py 2>&1 | grep -c Deprecation)"
S go_on_errors; python3 go.py 2>&1 | grep -c "^ChildProcessError"
S shared; python3 -c 'import mmap, os
own = [1]; both = mmap.mmap(-1, 4096); both[0] = 1
if os.fork() == 0: own[0] = 2; both[0] = 2; os._exit(0)
os.wait(); print("own memory:", own[0], "shared memory:", both[0])'
S wait_two; python3 -c 'import os
if os.fork() == 0: os._exit(3)
print(os.wait())'

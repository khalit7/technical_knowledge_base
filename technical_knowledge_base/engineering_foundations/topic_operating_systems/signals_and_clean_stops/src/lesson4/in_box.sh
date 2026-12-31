# Every run of lesson 4 that happens inside one container (called by run.sh). "=== name" starts a file of out/.
ses() { echo "\$ $1"; eval "$1"; }                                   # show a command and carry it out
until_text() { until grep -q "$1" "$2"; do sleep 0.05; done; }
mkdir -p /j /tmp/job; cp *.py *.sh /j; cd /j; python3 make_data.py /tmp/job/data.bin
echo "=== versions"; python3 -V; bash --version | head -1; python3 -c 'import torch; print(torch.__version__)'; uname -r | cut -d- -f1
echo "=== opening"
for sig in "" "-9 "; do rm -f /tmp/job/ckpt*; python3 train.py 1000000 > o.txt 2> err.txt & p=$!; until_text 'step 50' o.txt; echo "trainer $p"; echo "\$ kill $sig$p"; kill $sig$p; { wait $p; c=$?; } 2>/dev/null; tail -1 o.txt; echo "exit $c"; ses 'ls /tmp/job'; done
echo "=== defaults"; python3 defaults.py
echo "=== pending"
for i in $(seq 40); do /bin/true; done                   # so that no process number looks like an exit code
sleep 100 & p=$!; sleep 0.2; ses "kill -STOP $p"; sleep 0.2; ses "kill $p"; sleep 0.5; ses "grep -E 'State|ShdPnd' /proc/$p/status"; ses "kill -CONT $p"; { wait $p; echo "exit $?"; } 2>/dev/null
echo "=== taps"
python3 taps.py & p=$!; sleep 0.5
ses "kill -STOP $p"; sleep 0.1; ses "grep State /proc/$p/status"; for i in 1 2 3; do ses "kill $p"; done; sleep 0.3
ses "grep ShdPnd /proc/$p/status"; ses "kill -CONT $p"; sleep 0.5; echo "-- running, three signals, 0.3 s apart"; for i in 1 2 3; do ses "kill $p"; sleep 0.3; done
echo "=== paused"; ses "kill -STOP $p"; sleep 0.2; ses "kill $p"; sleep 1; ses "ps -o pid,stat,args -p $p"; ses "kill -9 $p"; { wait $p; echo "exit $?"; } 2>/dev/null
echo "=== during"; python3 during.py & p=$!; sleep 0.6; kill $p; sleep 0.2; kill $p; wait $p
echo "=== inherit"; python3 inherit.py
echo "=== taps20"; python3 - <<'P'
import os, signal, subprocess, sys, time
from collections import Counter
paused, running = Counter(), Counter()
for _ in range(20):
    for c in (paused, running):
        j = subprocess.Popen([sys.executable, 'taps.py'], stdout=subprocess.PIPE, text=True); time.sleep(0.3)
        if c is paused: j.send_signal(signal.SIGSTOP); time.sleep(0.05)
        for _ in range(3): j.send_signal(signal.SIGTERM); time.sleep(0 if c is paused else 0.05)
        if c is paused: j.send_signal(signal.SIGCONT)
        time.sleep(0.2); j.kill(); c[j.communicate()[0].count('tap')] += 1
print('paused: handler runs', dict(paused)); print('running, 0.05 s apart:', dict(running))
P
echo "=== halves"; python3 - <<'P'
import json, random, signal, subprocess, sys, time
random.seed(4)
for f in ('save_in_handler.py', 'save_after_step.py'):
    halves = []; shown = None
    for i in range(20):
        j = subprocess.Popen([sys.executable, f], stdout=subprocess.PIPE, text=True); time.sleep(0.6 + random.random() * 0.8); j.send_signal(signal.SIGTERM)
        out = j.communicate()[0].strip(); m = json.loads(out.split(': ', 1)[1]); h = m['layer1'] != m['layer2']; halves.append(h)
        if shown is None and (h or f == 'save_after_step.py'): shown = out
    print(f, 'half-updated:', sum(halves), 'of', len(halves), '|', shown)
P
echo "=== busy"; python3 busy.py; sleep 0.2
echo "=== kill_handler"; python3 -c 'import signal
for name in ["SIGTERM", "SIGKILL", "SIGSTOP"]:
    try: signal.signal(signal.Signals[name], print); print(name, "ok")
    except OSError as e: print(name, "OSError:", e)'
echo "=== family_ctrl_c"; python3 in_terminal.py "" ctrl-c python3 family.py
echo "=== family_kill"; python3 in_terminal.py "" kill:INT python3 family.py
echo "=== family_group"; python3 in_terminal.py "" group:TERM python3 family.py
echo "=== family_pgid"; python3 family.py & sleep 0.3; ps -eo pid,ppid,pgid,args | grep 'family[.]py'; wait
echo "=== job_ctrl_c"; for i in 1 2 3; do rm -f /tmp/job/ckpt*; NO_COLOR=1 PYTHON_COLORS=0 python3 in_terminal.py "step 50" ctrl-c python3 train.py 1000000 | sed -n '/\^C/,$p' | sed 's#"[^"]*/\([^/"]*\)"#"\1"#' | grep -v '^    ' | head -40; ls /tmp/job; done
echo "=== job_closed"; python3 in_terminal.py "step 50" close python3 train.py 1000000 | tail -1; ls /tmp/job
echo "=== left"; for i in 1 2 3; do python3 train.py 1000000 > o.txt 2>&1 & p=$!; until_text 'step 50' o.txt; a=$(date +%s%N); kill -9 $p; { wait $p; } 2>/dev/null; sleep 0.5; n=$(pgrep -fc 'train[.]py'); while pgrep -f 'train[.]py' > /dev/null; do sleep 0.1; done; echo "0.5 s after KILL: $n workers left; all gone after $(( ($(date +%s%N) - a) / 100000000 )) tenths of a second"; done
echo "=== busy_default"; sed 's/^signal.signal(.*//' busy.py > busy_default.py; a=$(date +%s%N); python3 -c "import torch"; b=$(date +%s%N); python3 busy_default.py; c=$?; echo "exit $c"; python3 - <<P
print("import alone", round(($b-$a)/1e9, 1))
P
python3 - <<'P'
import subprocess, sys, time
j = subprocess.Popen([sys.executable, "busy_default.py"], stdout=subprocess.PIPE, text=True); j.stdout.readline(); a = time.time(); c = j.wait(); print(f"ended {time.time()-a:.1f} s after the calculation began, {c}")
P
echo "=== thread_handler"; python3 -c 'import signal, threading; threading.Thread(target=lambda: signal.signal(signal.SIGTERM, print)).start()' 2>&1 | tail -1
echo "=== second_tap"; for k in 1 2; do python3 second_tap.py & p=$!; sleep 0.5; for i in $(seq $k); do kill -INT $p; sleep 0.3; done; { wait $p; echo "$k: exit $?"; } 2>/dev/null; done
echo "=== nohup"; for c in "" nohup; do python3 in_terminal.py "" close $c python3 -u small_job.py > o.txt 2>/dev/null & sleep 3; echo "'$c': $(pgrep -fc 'python3 -u small_job[.]py') running after the terminal was closed"; pkill -f 'small_job[.]py'; sleep 1; wait; done
echo "=== hidden"; sh -c 'python3 end_by.py KILL; echo "all done"' 2>/dev/null; echo "exit $?"
echo "with set -e:"; sh -c 'set -e; python3 end_by.py KILL; echo "all done"' 2>/dev/null; echo "exit $?"
echo "=== trap_code"; { cat small_job.py; echo 'raise SystemExit(3)'; } > job3.py; sed 's/small_job/job3/' start_trap.sh > trap3.sh; bash trap3.sh > o.txt & p=$!; sleep 1.2; kill $p; wait $p; c=$?; tail -1 o.txt; echo "the script ended with $c"
echo "=== codes"
one() { bash -c "$1; echo shell \$?" 2>/dev/null | tail -1 | tr '\n' ' '; python3 -c 'import subprocess, sys; r = subprocess.run(sys.argv[1:], stdout=-3, stderr=-3); print("python", r.returncode)' "${@:2}"; }
for s in INT TERM KILL SEGV; do echo -n "no handler, $s: "; one "python3 end_by.py $s" python3 end_by.py $s; done
echo -n "handler ends with sys.exit(0): "; one "python3 end_by.py TERM exit" python3 end_by.py TERM exit

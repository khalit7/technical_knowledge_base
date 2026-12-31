"""Lesson 21, broken job 3: "it hangs, no error, no CPU used." WRONG on purpose: a thread holds a lock while the workers are forked.
Cause in part 4. What tells: state S, CPU time that does not grow, all waiting in a futex; the stack shows the line. Cure: start the workers before the thread, or with spawn.
RUN: box -- python3 b3_stuck.py"""
import glob, re, signal, subprocess, sys, time

JOB = '''
import faulthandler, multiprocessing as mp, signal, sys, threading, time
faulthandler.register(signal.SIGUSR1)
log = threading.Lock()
def saver_thread():
    while True:
        with log: time.sleep(0.05)
def worker(n):
    with log: print(f"worker {n} started", flush=True)
if __name__ == "__main__":
    workers = [mp.Process(target=worker, args=(n,), name=f"worker {n}") for n in range(2)]; saver = threading.Thread(target=saver_thread, daemon=True)
    if sys.argv[1] == "wrong": saver.start(); time.sleep(0.02); [w.start() for w in workers]
    else: [w.start() for w in workers]; saver.start()
    [w.join() for w in workers]; print("both workers are done", flush=True)
'''
open('/tmp/job.py', 'w').write(JOB)
for way in ('wrong', 'cured'):
    print('--', 'the thread first, then the workers' if way == 'wrong' else 'the workers first, then the thread', flush=True)
    job = subprocess.Popen([sys.executable, '-W', 'ignore', '/tmp/job.py', way], stderr=subprocess.PIPE, text=True)
    try: job.wait(4); continue
    except subprocess.TimeoutExpired: pass
    kids = []
    for p in glob.glob('/proc/[0-9]*'):
        s = open(p + '/stat').read().rsplit(')', 1)[1].split()
        if s[1] == str(job.pid): kids.append(int(p.split('/')[-1])); print(f"   nothing for 4 s; worker {len(kids) - 1}: state {s[0]}, CPU time {int(s[11]) + int(s[12])} ticks, waits in {open(p + '/wchan').read()}")
    import os
    os.kill(kids[0], signal.SIGUSR1); time.sleep(0.5); [os.kill(k, 9) for k in kids]; job.kill()
    print('   where it stands:', next(l.strip() for l in job.communicate()[1].splitlines() if 'job.py' in l), '=', JOB.strip().splitlines()[7].strip(), flush=True)

"""Lesson 13: two locks taken in opposite order (WRONG on purpose), then the stuck program looked at from outside.
RUN: box -x --cap-add=SYS_PTRACE -- python3 s13_deadlock.py"""
import glob, os, re, signal, subprocess, sys, time

JOB = '''
import faulthandler, signal, threading, time
faulthandler.register(signal.SIGUSR1)                    # on this signal: print where every thread stands
model, log = threading.Lock(), threading.Lock()

def step_thread():
    with model:
        time.sleep(0.1)
        with log: print('step written')

def saver_thread():
    with FIRST:
        time.sleep(0.1)
        with SECOND: print('checkpoint saved')

a, b = threading.Thread(target=step_thread, name='step thread'), threading.Thread(target=saver_thread, name='saver thread')
a.start(); b.start(); a.join(); b.join(); print('done')
'''


def look(pid):
    for t in sorted(glob.glob(f'/proc/{pid}/task/*')):
        state = re.search(r'State:\t(.*)', open(t + '/status').read())[1]
        print(f"   thread {t.split('/')[-1]}: state {state}, waits in {open(t + '/wchan').read()}, CPU time so far {sum(map(int, open(t + '/stat').read().rsplit(')', 1)[1].split()[11:13]))} ticks")


for order, first, second in (('opposite order', 'log', 'model'), ('same order', 'model', 'log')):
    print(f'-- {order}', flush=True)
    open('/tmp/job.py', 'w').write(JOB.replace('FIRST', first).replace('SECOND', second))
    job = subprocess.Popen([sys.executable, '-u', '/tmp/job.py'], stderr=subprocess.PIPE, text=True)
    try: job.wait(2); continue
    except subprocess.TimeoutExpired: print('   nothing printed for 2 s; from outside:')
    look(job.pid); time.sleep(1); print('   one second later:'); look(job.pid)
    print('   kill -USR1: where does each thread stand?'); job.send_signal(signal.SIGUSR1); time.sleep(0.5); job.kill()
    print('     ' + job.communicate()[1].strip().replace('\n', '\n     '), flush=True)

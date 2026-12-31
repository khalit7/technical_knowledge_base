"""Starts the job 20 times in an empty folder, sends KILL 2.0, 2.1, ... 3.9 s after its first save, and says what the restart would find."""
import collections, os, shutil, signal, subprocess, sys, time
import torch
found = collections.Counter()
for k in range(20):
    shutil.rmtree('/tmp/t', ignore_errors=True); os.mkdir('/tmp/t')
    job = subprocess.Popen([sys.executable, '/work/' + sys.argv[1]], cwd='/tmp/t', stdout=subprocess.PIPE, text=True)
    job.stdout.readline(); time.sleep(2 + k / 10); job.send_signal(signal.SIGKILL); job.wait()
    size = os.path.getsize('/tmp/t/ckpt.pt')
    try: torch.load('/tmp/t/ckpt.pt'); text = 'whole'
    except Exception as e: text = str(e)[:90]
    found['0 bytes' if size == 0 else 'whole' if text == 'whole' else 'a part of the bytes'] += 1
    print(k + 1, size, text.replace('\n', ' '), flush=True)
print(dict(found))

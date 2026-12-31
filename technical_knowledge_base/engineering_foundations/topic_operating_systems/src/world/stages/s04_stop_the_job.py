"""Lesson 4: the job is told to stop in the middle of its work, in three ways.
RUN: box -c 4 -- python3 s04_stop_the_job.py"""
import os, shutil, signal, subprocess, sys, time

for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGKILL):
    shutil.rmtree('/tmp/job', ignore_errors=True); os.mkdir('/tmp/job')
    subprocess.run([sys.executable, 'make_data.py', '/tmp/job/data.bin'], check=True)
    job = subprocess.Popen([sys.executable, 'train.py', '1000000'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for line in job.stdout:
        if line.startswith('step'): break                # it is training: now stop it
    job.send_signal(sig)
    out, err = job.communicate()
    code = job.returncode                                # Python writes -9 for "ended by signal 9"; a shell writes 128 + 9 = 137
    said = [l for l in out.splitlines() if 'step' in l and 'loss' not in l] or [l for l in err.splitlines() if l][-1:] or ['nothing']
    print(f"{sig.name:8} number {sig.value:2}  exit code {code if code >= 0 else f'{128 - code} in a shell'}, checkpoint: {'yes' if os.path.exists('/tmp/job/ckpt.pt') else 'no'}, last words: {said[0]}", flush=True)
    time.sleep(1)
    left = [p for p in os.listdir('/proc') if p.isdigit() and 'train.py' in open(f'/proc/{p}/cmdline').read()]
    print(f'         a second later, processes of the job left: {len(left)}', flush=True)

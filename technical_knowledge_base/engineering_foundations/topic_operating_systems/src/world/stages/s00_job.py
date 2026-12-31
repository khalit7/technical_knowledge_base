"""Lesson 0: the job from start to exit, and what it asked the kernel for on the way.
RUN: box -c 4 -C 8-11 -- python3 s00_job.py"""
import collections, os, re, subprocess, sys

os.mkdir('/tmp/job')
subprocess.run([sys.executable, 'make_data.py', '/tmp/job/data.bin'], check=True)
print('dataset:', os.path.getsize('/tmp/job/data.bin'), 'bytes', flush=True)
subprocess.run([sys.executable, 'train.py', '300'], check=True)
print('checkpoint:', os.path.getsize('/tmp/job/ckpt.pt'), 'bytes', flush=True)

# the same again with 150 steps (one epoch), every question to the kernel written down (this makes it slow, not different)
subprocess.run(['strace', '-f', '-qq', '-o', '/tmp/trace', sys.executable, 'train.py', '150'], check=True, stdout=subprocess.DEVNULL)
calls = [m[2] for m in re.finditer(r'^(\d+) +(\w+)\(', open('/tmp/trace').read(), re.M)]
count = collections.Counter(calls)
trace = open('/tmp/trace').read()
born = [('CLONE_THREAD' in line) for line in re.findall(r'^\d+ +clone3?\(.*', trace, re.M)]
print(f'150 steps traced: {len(calls):,} system calls of {len(count)} kinds; processes started {born.count(False)}, threads started {born.count(True)}')
print('most frequent:', ', '.join(f'{k} {v:,}' for k, v in count.most_common(8)))
before = trace[:trace.index('trainer is process')]
print('before the first line was printed:', f"{len(re.findall(r'^[0-9]+ +[a-z_0-9]+[(]', before, re.M)):,}", 'calls; files opened', len(re.findall(r'openat\(.*= \d+$', before, re.M)))

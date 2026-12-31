"""Lesson 1: 100,000 bytes read in three ways. The same bytes, different numbers of questions.
RUN: box -- python3 s01_read.py"""
import os, re, subprocess, sys

WAYS = {'one byte at a time, asking the kernel each time': "f = open('/tmp/data', 'rb', buffering=0)\nwhile f.read(1): pass",
        'one byte at a time, Python reads ahead': "f = open('/tmp/data', 'rb')\nwhile f.read(1): pass",
        'everything at once': "f = open('/tmp/data', 'rb', buffering=0)\nf.read(100000)"}
if __name__ == '__main__':
    open('/tmp/data', 'wb').write(os.urandom(100_000))
    for name, code in WAYS.items():
        subprocess.run(['strace', '-P', '/tmp/data', '-e', 'trace=read', '-o', '/tmp/trace', sys.executable, '-c', code])
        got = [int(n) for n in re.findall(r'^read.*= (\d+)$', open('/tmp/trace').read(), re.M)]
        print(f'{name:50} {len(got):7,} read calls, {sum(got):,} bytes, the largest {max(got):,}')
    # what happens on a mistake: the kernel answers with a number, Python makes an exception of it
    print(subprocess.run(['strace', '-e', 'trace=openat', '-P', '/tmp/nothing', sys.executable, '-c', "open('/tmp/nothing')"], capture_output=True, text=True).stderr.strip())

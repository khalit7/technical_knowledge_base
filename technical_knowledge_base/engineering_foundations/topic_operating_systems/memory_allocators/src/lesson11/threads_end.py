"""threads.py, but each thread ends before the next one starts: is its heap used again?"""
import os, threading
def memory(n):
    v = {l.split(':')[0]: int(l.split()[1]) * 1024 / 1e6 for l in open('/proc/self/status') if l.startswith(('VmSize', 'VmRSS'))}; print(n, 'ended:', {k: round(x) for k, x in v.items()})
kept = []
def job():
    records = [os.urandom(1000) for i in range(25_000)]; kept.append(records[-1])
memory(0)
for n in range(1, 9):
    t = threading.Thread(target=job); t.start(); t.join(); memory(n)

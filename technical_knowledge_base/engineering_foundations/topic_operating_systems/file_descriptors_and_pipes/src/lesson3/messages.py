# from a trace of strace -f -y: how many bytes each write into a pipe took, also if strace shows it in two halves: first the trainer's request (the 64 indices), then the worker's answer
import re, sys
open_, out = {}, []
for l in open(sys.argv[1]):
    p = l.split()[0]
    if m := re.search(r' write\((\d+)<pipe:', l):
        if r := re.search(r'\) += (\d+)', l): out.append((p, int(r[1])))
        else: open_[p] = 1
    elif '<... write resumed>' in l and open_.pop(p, 0): out.append((p, int(re.search(r'= (\d+)', l)[1])))
print(' '.join(str(n) for p, n in out if n >= 100))

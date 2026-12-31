"""What one line of Python asks the kernel for. Each line runs between two marks (a question about a file that does not exist), so the trace can be cut."""
import collections, os, re, subprocess, sys
LINES = [('sum', 'x = sum(range(1_000_000))'), ('print', 'print("hi", flush=True)'), ('open', 'f = open("data.txt")'), ('read', 'text = f.read()'), ('close', 'f.close()'), ('time', 'time.time()'), ('time1000', 'for i in range(1000): time.time()'),
         ('sleep', 'time.sleep(0.1)'), ('getpid', 'os.getpid()'), ('random', 'random.random()'), ('bytes', 'b = bytearray(100_000_000)'), ('import json', 'import json'), ('import numpy', 'import numpy'), ('import torch', 'import torch')]
if len(sys.argv) > 1:
    import random, time
    for i, (n, line) in enumerate(LINES):
        code = compile(line, 'line', 'exec')
        os.access(f'/mark/{i}', 0); exec(code); os.access('/mark/end', 0)
else:
    open('data.txt', 'w').write('12 numbers\n')
    subprocess.run(['strace', '-f', '-o', 'trace', sys.executable, 'lines.py', 'go'], stdout=subprocess.DEVNULL, check=True)
    now = None; got = collections.defaultdict(list)
    for l in open('trace'):
        m = re.search(r'"/mark/(\w+)"', l)
        if m: now = None if m[1] == 'end' else int(m[1])
        elif now is not None and '(' in l and 'resumed>' not in l: got[now].append(re.sub(r'^\d+ +', '', l.rstrip()))
    for i, (n, line) in enumerate(LINES):
        c = collections.Counter(re.match(r'\w+', l)[0] for l in got[i])
        print(f'{len(got[i]):6}  {line:36} ' + ', '.join(f'{k} {v}' for k, v in c.most_common(5)))
        if len(got[i]) < 9:
            for l in got[i]: print('            ' + l[:150])

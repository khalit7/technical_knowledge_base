"""How many of Python's arenas are in use after each step of names.py, from sys._debugmallocstats (Python 3.13)."""
import ctypes, os, re, subprocess, sys
if len(sys.argv) > 1:
    show = lambda w: (print('==', w, file=sys.stderr, flush=True), sys._debugmallocstats())
    show('start'); names = [f'/data/shard_{i % 1000:04d}/sample_{i:08d}.jpg' for i in range(1_000_000)]; show('all')
    names = names[::10_000]; show('100 kept'); ctypes.CDLL(None).malloc_trim(0); show('trimmed'); names = []; show('none')
else:
    e = subprocess.run([sys.executable, __file__, 'x'], capture_output=True, text=True).stderr
    for p in e.split('== ')[1:]:
        print(p.split('\n')[0], '; '.join(re.findall(r'# arenas allocated current += +[\d,]+|\d+ arenas \* \d+ bytes/arena', p)), re.findall(r'^ +\d+ +80 .*', p, re.M))

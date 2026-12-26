"""python3 failures/run_all.py [f03 ..]   runs every failure in its own container, two at a time, and writes out/f*.txt (on the host, not in the container)"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); F = [f for f in sorted(glob.glob(H + '/failures/f[0-9]*.py')) if not sys.argv[1:] or os.path.basename(f)[:3] in sys.argv[1:]]; me = os.environ.get('NAME', 'proto-world')
def one(a):
    i, f = a; p = subprocess.run(['sh', H + '/run.sh', 'failures/' + os.path.basename(f)], capture_output=True, text=True, env=dict(os.environ, NAME=f'{me}-f{i}')); open(H + '/out/' + os.path.basename(f)[:-3] + '.txt', 'w').write(p.stdout + p.stderr); return os.path.basename(f), p.returncode
with ThreadPoolExecutor(2) as e:
    for n, c in e.map(one, enumerate(F)): print('ok  ' if not c else 'FAIL', n)

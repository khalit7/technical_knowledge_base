"""Everything that lesson 6 prints or counts, on torch 2.16.0, CPU only (about two minutes; on_card.sh is for the card). Writes l6.json.
usage: PYTHONPATH= <venv>/bin/python -B measure.py      KB_TMP=<a folder for its files>
Every program in code/ is run as it stands on the page, in a process of its own; its output, or the last line of its error, is what the page shows. more.py holds the counts named in the text.
Never more than 4 processes at one time, workers included."""
import contextlib, io, json, os, re, runpy, shutil, subprocess, sys, tempfile
os.environ.update(CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(H + '/../../../src/world')
work = tempfile.mkdtemp(dir=os.environ.get('KB_TMP')); shutil.copy(W + '/book.txt', work)
os.chdir(work); sys.path.insert(0, H + '/code')
run = lambda *a: subprocess.run([sys.executable, '-B', *a], cwd=work, capture_output=True, text=True)
def pages():
    """pages.py starts three workers: it runs in this process, so that there are never more than four."""
    say = io.StringIO()
    with contextlib.redirect_stdout(say): runpy.run_path(H + '/code/pages.py', run_name='__main__')
    return say.getvalue().rstrip('\n')


only = sys.argv[1:]                                                     # names: run only these again
D = json.load(open(H + '/l6.json')) if only else {'programs': {}, 'repeats': []}
for f in sorted(os.listdir(H + '/code')):
    n = f[:-3]
    if only and n not in only: continue
    if n == 'pages': D['programs'][n] = {'out': pages()}; print(n); continue
    r = run(f'{H}/code/{f}'); D['programs'][n] = {'out': r.stdout.rstrip('\n')}
    if r.returncode: D['programs'][n]['error'] = r.stderr.strip().split('\n')[-1]
    print(n, r.returncode)
if not only or 'repeats' in only: D['repeats'] = [pages().split('\n') for _ in range(2)]      # the counts of the puzzle twice more
for n in 'uneven busy cheap pids turns memory draws own order ahead_state resume messages spawn once fill shared exact epochs wrong spawned late way_out tight'.split():
    if only and n not in only: continue
    r = run(f'{H}/more.py', n); assert r.returncode == 0, r.stderr
    v = r.stdout.strip().split('\n')[-1]; v = re.sub(r'File \\"[^"]*/', r'File \\"', v); v = re.sub(r'pid\(s\) \d+', 'pid(s) 12345', v); D[n] = json.loads(v); print(n)
D['torch'], D['python'] = run('-c', 'import torch,sys;print(torch.__version__, sys.version.split()[0])').stdout.split()
json.dump(D, open(H + '/l6.json', 'w'), indent=1); shutil.rmtree(work)

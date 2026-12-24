"""Runs every failure and the two-rank scripts on the CPU and writes what they print to outputs.json (without this computer's folders).
The GPU timer (f09) is left alone: sh gpu/run.sh runs it.      python failures/run_all.py"""
import glob, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.realpath(__file__)); W = os.path.dirname(HERE); sys.path.insert(0, W)
import ptw, torch
env = {**os.environ, 'PYTHONPATH': f'{W}:{W}/stages', 'PYTHONDONTWRITEBYTECODE': '1', 'OMP_NUM_THREADS': '4', 'PY': sys.executable, 'CUDA_VISIBLE_DEVICES': ''}
out = {'about': 'What each script printed. Written by failures/run_all.py.', 'torch': torch.__version__}


def clean(text):
    text = re.sub(r'(?m)^[VWE]\d{4} [\d:.]+ \d+ (\S+\] )', r'\1', ptw.scrub(text))      # the log's date and process number
    return re.sub(r'[ \t]+$', '', text, flags=re.M).rstrip()


for path in sorted(glob.glob(HERE + '/f*.py')) + [W + '/ranks/two_ranks.py', W + '/ranks/hang.py']:
    name = os.path.basename(path)[:-3]
    if 'gpu' in name:
        continue
    cmd = ['sh', W + '/ranks/run.sh', path] if '/ranks/' in path else ['nice', '-n', '15', sys.executable, path]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
    lesson = int(re.search(r'Lesson (\d+)', open(path).read()).group(1))
    out[name] = {'lesson': lesson, 'printed': clean(r.stdout).split('\n')}
    if name in ('f11_graph_break', 'f12_recompile'):
        out[name]['log'] = clean(r.stderr).split('\n')
    print('ok  ' if r.returncode == 0 else 'FAIL', name)
    if r.returncode:
        sys.exit(clean(r.stderr)[-1500:])
old = {}
if os.path.exists(HERE + '/outputs.json'):
    old = json.load(open(HERE + '/outputs.json'))
json.dump({**out, **{k: v for k, v in old.items() if k == 'f09_timer_gpu'}}, open(HERE + '/outputs.json', 'w'), indent=1)

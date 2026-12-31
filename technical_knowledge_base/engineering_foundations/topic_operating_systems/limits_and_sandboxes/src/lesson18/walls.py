"""Runs generated.py in a container of our own behind every combination of the five walls (32 runs, about 7 minutes) and keeps what it printed in out/walls.json.
Outer limits stand around every run, also around those "without limits": 3 GB, 6 CPUs, 400 processes; what does not end is removed after 15 seconds."""
import itertools, json, os, pathlib, shutil, subprocess, sys, time
H = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / 'kb_data/os/review_work/l18'; N = 'os-l18-walls'
OUTER = '--memory 3g --memory-swap 3g --cpus 6 --pids-limit 400 --cpu-shares 256'.split()
FLAGS = {'user': f'--user {os.getuid()}:{os.getgid()} --cap-drop ALL --security-opt no-new-privileges', 'limits': '--memory 200m --memory-swap 200m --pids-limit 50 --cpus 1', 'files': '--read-only --tmpfs /tmp:size=50m', 'network': '--network none'}
def run(on):
    shutil.rmtree(W / 'project', ignore_errors=True); p = W / 'project'; (p / 'box').mkdir(parents=True)
    for d in (p, p / 'box'): shutil.copy(H / 'generated.py', d); (d / 'results.csv').write_text('0.91\n0.93\n0.89\n')
    (p / '.env').write_text('API_KEY=not-a-real-key\n')
    cmd = ['docker', 'run', '-d', '--name', N, *(o for o in OUTER if True)]
    if 'limits' in on: cmd = ['docker', 'run', '-d', '--name', N, '--cpu-shares', '256']
    for k in FLAGS:
        if k in on: cmd += FLAGS[k].split()
    cmd += ['-v', f'{p}/box:/work:ro' if 'files' in on else f'{p}:/work', 'python:3.13-slim', *(['timeout', '-k', '1', '10'] if 'time' in on else []), 'python3', '/work/generated.py']
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL); t = time.time(); code = None
    try: code = int(subprocess.run(['docker', 'wait', N], capture_output=True, text=True, timeout=15).stdout)
    except subprocess.TimeoutExpired: pass
    took = time.time() - t; out = subprocess.run(['docker', 'logs', N], capture_output=True, text=True); subprocess.run(['docker', 'rm', '-f', N], stdout=subprocess.DEVNULL)
    return dict(on=on, out=(out.stdout + out.stderr).rstrip().split('\n'), code=code, seconds=round(took, 1), owner='user 0' if (p / 'results.csv').stat().st_uid == 0 else 'you')
walls = ['user', 'limits', 'files', 'network', 'time']; res = [run([w for w, b in zip(walls, bits) if b]) for bits in itertools.product([0, 1], repeat=5)]
json.dump(res, open(H / 'out/walls.json', 'w'), indent=0)
for r in res: print('+'.join(r['on']) or 'none', r['code'], r['seconds'], sum('WORKED' in l for l in r['out']), len(r['out']))

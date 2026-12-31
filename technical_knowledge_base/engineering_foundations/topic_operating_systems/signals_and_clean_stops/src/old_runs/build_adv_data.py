"""Writes ../parts/22_js_data.js (window.PD, window.PD_MASKS) for the Advanced tab from the recordings of October 2026 in this folder (taken over from lesson 2's src/runs). python3 old_runs/build_adv_data.py"""
import glob, json, os, re
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/{n}').read(); pd = {}
s = R('sigqueue.txt'); m = re.search(r'sent (\d+) SIGUSR1, handler ran (\d+) times; sent (\d+) SIGRTMIN, handler ran (\d+) times', s); q = re.search(r'read (\d+) SIGUSR1 records and (\d+) SIGRTMIN records', s)
pd['sigq'] = {'sent': int(m[1]), 'usr1': int(m[2]), 'rt': int(m[4]), 'sfd_usr1': int(q[1]), 'sfd_rt': int(q[2]), 'sigpending': int(re.search(r'RLIMIT_SIGPENDING soft (\d+)', s)[1]), 'raw': s.strip()}
pd['latency'] = [{'case': p[0], 'rep': int(p[1].split()[1]), 'work_s': float(p[2].split()[1]), 'handler_ms': float(p[3].split()[1]), 'left_ms': float(p[4].split()[-2])} for p in (l.split('|') for l in R('py_handler_latency.txt').splitlines()) if len(p) == 5]
runs = []
for f in sorted(glob.glob(H + '/shutdown/*.txt')):
    t = open(f).read(); v, r = os.path.basename(f)[:-4].rsplit('_', 1)
    runs.append({'v': v, 'rep': int(r), 'stop_s': float(re.search(r'stop_seconds ([\d.]+)', t)[1]), 'code': int(re.search(r'exit_code (\d+)', t)[1]), 'got_signal': len(re.findall('got signal 15', t)), 'ckpt': 'phase ckpt_end' in t, 'worker_killed': 'is killed by signal: Terminated' in t,
                 'tree': t.split('--- process tree before stop (ps inside the container)\n')[1].split('--- result')[0].rstrip(), 'log': t.split('--- container log (per-step lines dropped except the last 3)\n')[1].rstrip()})
pd['shutdown'] = runs
p = R('proc_snapshot.txt'); a, b = p.split('== MAIN /proc')[1].split('== WORKER /proc'); g = lambda s, k: re.search(k + r':\s*([0-9a-f]+)', s)[1]
masks = {n: {'ign': g(s, 'SigIgn'), 'cgt': g(s, 'SigCgt'), 'blk': g(s, 'SigBlk')} for n, s in (('main', a), ('worker', b))}
J = lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False)
open(H + '/../parts/22_js_data.js', 'w').write(f'// Written by src/old_runs/build_adv_data.py; do not edit by hand.\nwindow.PD={J(pd)};\nwindow.PD_MASKS={J(masks)};\n'); print(masks, len(runs))

"""The recorded runs of the older pages (Linux 5.10, arm64, October 2026; old_runs/) for the Advanced tab: writes parts/22_js_data.js, window.CD.
Copied and cut from lesson 12's make_data.py: only the values that this page shows.  python3 make_data.py"""
import json, pathlib, re, statistics as st
H = pathlib.Path(__file__).parent; O = H / 'old_runs'; raw = {k: (O / f'out_{k}.txt').read_text() for k in ('condvar', 'deadlock', 'mp_futex', 'pingpong', 'job_threads', 'deadlock_c', 'forklock')}; v = {}; f1 = lambda x: f'{x:.1f}'
pp = {}
for m in re.finditer(r'(\dcpu) mode (\w+) N \d+ round_trip_us ([\d.]+)', raw['pingpong']): pp.setdefault(m[1], {}).setdefault(m[2], []).append(float(m[3]))
pp = {c: {k: st.median(x) for k, x in d.items()} for c, d in pp.items()}
for c in pp: v[f'pp.{c}.futex.half'] = f1(pp[c]['futex'] / 2)
v['pp.1cpu.spin.ms'] = f1(pp['1cpu']['spin'] / 1000); v['pp.2cpu.spin.rt2'] = f"{pp['2cpu']['spin']:.2f}"; v['pp.spin.ratio'] = f"{round(pp['1cpu']['spin'] / pp['2cpu']['spin'], -3):,.0f}"
v['lk.S1.sysc.wall'] = json.loads((O / 'kept_values.json').read_text())['lk.S1.sysc.wall']   # measured on lesson 12's page (locks.c)
e = [int(x) for x in re.findall(r'mode if .* woke_to_empty_slot (\d+)', raw['condvar'])]; r = [int(x) for x in re.findall(r'mode while .* rechecks (\d+)', raw['condvar'])]
v['cv.if.empty'] = f'{min(e)} to {max(e)}'; v['cv.while.rechecks'] = f'{min(r)} to {max(r)}'; v['cv.onecond.hangs'] = f"{raw['condvar'].count('onecond N 200000 HANG')} of {raw['condvar'].count('mode onecond')}"
job = {}
for b in re.split(r'(?=## torch threads )', raw['job_threads']):
    m = re.match(r'## torch threads (\d+)', b)
    if m: job[m[1]] = b; v[f'job.{m[1]}.futex_per_step'] = str(round(int(re.search(r'calls: futex (\d+) (\d+)', b)[1]) / int(re.search(r'steps during the window (\d+)', b)[1])))
rc = json.loads((O / 'recompute_out.json').read_text())['lab']; v.update({f'lab.{k}.{q}': f'{d[q]:,}' for k, d in rc.items() for q in ('schedules', 'bug')})
data = dict(raw=raw, v=v, pp=pp, job=job, lab=json.loads((O / 'lab_programs.json').read_text()), labcheck=rc)
(H / 'parts/22_js_data.js').write_text('// written by src/make_data.py from src/old_runs; do not edit by hand\nwindow.CD=' + json.dumps(data, separators=(',', ':')) + ';\n')
# every number written in the Advanced tab must be the recorded one
bad = [(k, t, v.get(k)) for f in sorted((H / 'parts').glob('3*_tab_adv_*.html')) for k, t in re.findall(r'data-k="([^"]+)">([^<]*)<', f.read_text()) if v.get(k) != t]; print('make_data:', len(v), 'values, wrong in the text:', bad); raise SystemExit(bool(bad))

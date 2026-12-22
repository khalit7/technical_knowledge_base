"""Recompute the step-by-step estimate of the Numbers tab (parts/28_js_rd_est.js) from its inputs, and compare with the numbers its text prints.
Run from src/num: python3 recompute_est.py   (exit 1 on a mismatch)"""
import math, re, sys
E = dict(users=10e6, dau=.10, per=10, out=400, peak=2.0, gpu=2000, stream=10, bytes=2000, head=1.2)
SHAPE = [0.4,0.3,0.25,0.25,0.3,0.4,0.55,0.75,0.95,1.1,1.2,1.25,1.25,1.2,1.15,1.15,1.2,1.3,1.45,1.65,1.85,2.0,1.3,0.8]
assert abs(sum(SHAPE) / 24 - 1) < 1e-9
msgs = E['users'] * E['dau'] * E['per']; avg = msgs / 86400; peak = avg * E['peak']
ga, gp = math.ceil(avg * E['out'] / E['gpu']), math.ceil(peak * E['out'] * E['head'] / E['gpu'])
dem = [s * avg * E['out'] for s in SHAPE]
over = sum(d > ga * E['gpu'] for d in dem); idle = sum(max(0, gp * E['gpu'] - d) for d in dem) / E['gpu']
day = msgs * 2 * E['bytes'] / 1e9
want = {f'{avg:.1f}': 'average/s', f'{peak:.1f}': 'busy hour/s', f'{ga} GPUs': 'GPUs, average', f'{gp} GPUs': 'GPUs, peak', f'{peak*E["stream"]:,.0f}': 'streams',
        f'short for {over} of 24': 'hours short', f'{idle:.1f} of {gp*24:,}': 'idle GPU-hours', f'{day:.0f} GB a day': 'text a day', f'{day*365/1000:.1f} TB a year': 'text a year'}
t = re.sub(r'<[^>]+>|&[a-z]+;', ' ', open(__file__.rsplit('num/', 1)[0] + 'parts/32_tab_num.html' if 'num/' in __file__ else '../parts/32_tab_num.html').read())
bad = [k for k in want if k not in t]
print({v: k for k, v in want.items()}, 'missing from the text:', bad); sys.exit(bool(bad))

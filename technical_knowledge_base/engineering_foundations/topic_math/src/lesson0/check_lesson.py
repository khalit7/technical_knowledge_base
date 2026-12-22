"""Lesson 0's checks: the page's code and output are the script files; the scripts still print that output; every decimal in the Reading tab is known.
usage: CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1 <python with numpy and torch> lesson0/check_lesson.py   (from src/)"""
import html, json, math, re, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text()
t = page[page.index('id="t-read"'):page.index('id="t-more"')]
for pid, f in (('m0-np', 'numpy_step.py'), ('m0-npo', 'numpy_step.out'), ('m0-pt', 'torch_step.py'), ('m0-pto', 'torch_step.out')):
    got = html.unescape(re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1))
    if got.strip() != (here / f).read_text().strip(): print('page differs from', f); bad += 1
for f in ('numpy_step', 'torch_step'):
    r = subprocess.run([sys.executable, str(here / (f + '.py'))], capture_output=True, text=True)
    if r.stdout.strip() != (here / (f + '.out')).read_text().strip(): print(f, 'prints something else now', r.stderr[-300:]); bad += 1
known = set()
def walk(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v): known.update(f'{abs(v):.{d}f}' for d in range(1, 7))
    elif isinstance(v, dict): [walk(u) for u in v.values()]
    elif isinstance(v, list): [walk(u) for u in v]
walk(json.loads((src / 'world/numbers.json').read_text())); walk(json.loads((here / 'l0.json').read_text()))
e = math.e  # arithmetic shown on the page: powers, logs, the promised and real fall, loss to probability
walk([e, e**2, 1/e, math.log(10), math.log(3), math.log(50257), math.exp(-.693), .5, .001, .002, 1.999, .1, .3, -math.log(.01), .01, .99, 1 - .0900306,
      -math.log(e / (e + 2)), math.exp(-5.404), math.exp(-2.95), .0005, .635, 4.4816891, 36.1, .00182, -.00091, 1 - .66524])
txt = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<pre.*?</pre>|<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)))
nums = set(re.findall(r'(?<![\w.])\d+\.\d+(?![\w.]*\.\d)', txt)); miss = sorted(nums - known, key=float)
ints = set(re.findall(r'\b\d{1,3}(?:,\d{3})+\b', txt)); flat = set()
def walk_int(v):
    if isinstance(v, bool): return
    if isinstance(v, int) or (isinstance(v, float) and math.isfinite(v) and v == int(v)): flat.add(int(v))
    elif isinstance(v, dict): [walk_int(u) for u in v.values()]
    elif isinstance(v, list): [walk_int(u) for u in v]
walk_int(json.loads((src / 'world/numbers.json').read_text())); walk_int(json.loads((here / 'l0.json').read_text()))
# 50,257: GPT-2's vocabulary (its published config); 256,000: the grown model's last table, 2,000 words x 128; 1,000: an example score
# 4,006,918 training words, and six passes over them in whole batches of 128: world/README.md
flat |= {50257, 2000 * 128, 1000, 4006918, 6 * (4006918 // 128)}
odd = sorted(i for i in ints if int(i.replace(',', '')) not in flat); print(len(ints), 'large integers; not known:', ' '.join(odd) or 'none'); bad += len(odd)
print(len(nums), 'distinct decimals; not known:', ' '.join(miss) or 'none'); bad += len(miss)
print('problems', bad); sys.exit(1 if bad else 0)

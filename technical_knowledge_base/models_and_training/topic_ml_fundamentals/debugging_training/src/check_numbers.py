"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=3 python -B src/check_numbers.py
1. sums written in digits are worked out again; 2. table rows and numbers in the text are rebuilt from out/*.json (compute.py);
3. the printed code is run again and must give the printed output (same torch version only)."""
import contextlib, html, io, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '../../src/world')]; sys.dont_write_bytecode = True
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S); raw = raw[raw.index('id="t-read"'):raw.index('id="t-debug"')]
flat = lambda c: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip()
rows = [[flat(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', raw, flags=re.S)]; page = flat(raw)
J = {f[:-5]: json.load(open(os.path.join(H, 'out', f))) for f in os.listdir(os.path.join(H, 'out')) if f.endswith('.json')}; bad = 0; n = dict(sums=0, rows=0, numbers=0)


def fail(*a):
    global bad
    bad += 1; print(*a)


def row(*c):
    n['rows'] += 1
    if not any(r[:len(c)] == list(c) for r in rows): fail('NO SUCH ROW', c)


def has(*s):
    for x in s:
        n['numbers'] += 1
        if x not in page: fail('NOT ON PAGE', x)


def eq(shown, value, d):
    n['sums'] += 1
    if abs(shown - value) > .5 * 10 ** -d + 1e-9: fail('ARITHMETIC', shown, value)


for a in [(.693, math.log(2), 3), (2.303, math.log(10), 3), (6.91, math.log(1000), 2), (4.16, math.log(64), 2), (1.687, -math.log(.185), 3), (.205, -math.log(.815), 3), (.312, .185 * 1.687, 3), (.167, .815 * .205, 3), (.479, .312 + .167, 3), (3.0, -math.log(.05), 1), (.62, 1 / (1 + math.exp(-.5)), 2), (.47, -math.log(.622), 2), (.97, -math.log(.378), 2), (.88, .18 * .47 + .82 * .97, 2), (.73, 1 / (1 + math.exp(-1)), 2), (.005, math.hypot(.003, .004), 4), (.5, math.hypot(.3, .4), 3), (.01, .005 / .5, 4),
          (10, (0 + 20 + 20 + 0) / 4, 1), (1.61, math.log(5), 2), (.0707, 10 * .01 * .7071, 4), (.0000018, .0707 ** 5, 7), (.141, math.sqrt(2 / 100), 3), (.02, .003 / .14, 2), (11.76, math.log(128256), 2), (-1.5, math.log(.18 / .82), 1), (5.69, 1166 * 20 / 4096, 2), (1166, 2 * 11 * 53, 0), (8.09, 2 * 18 * 46 * 20 / 4096, 2), (224, 8 * 7 * 4, 0)]: eq(*a)
assert 6 * 64 + 64 + 64 * 64 + 64 + 64 + 1 == 4673
F, O, I, P = J['faults'], J['onebatch'], J['inside'], J['pairs']['against healthy']; f3 = lambda v: f'{v:.3f}'; h = lambda k: f3(F[k]['held']['mean']); g = F['healthy']['first']; ax = J['axis']; ca, cb = ax['batch 64, softmax over classes'], ax['batch 64, softmax over the batch']
row('inbox, yes or no, 32 starts', '0.693', f3(g['mean']), f"{g['low']:.3f} to {g['high']:.3f}"); row('digits, 10 classes, 20 starts', '2.303', f3(ca['first']['mean']), f"{ca['first']['low']:.3f} to {ca['first']['high']:.3f}")
B = J['batch16']['raw mean, sd'][0][3]; row('scaled', '0', '0.69', h('healthy')); row('not scaled, age in days', f'{B:.0f}', f"{F['clues not scaled']['first']['mean']:.1f}", h('clues not scaled')); m = F['account age in minutes']; row('not scaled, age in minutes', f'{round(194.4 * 1440):,}', "thousands", "huge"); assert m['held']['low'] > 5; has(f"between {round(m['first']['low'], -2):,.0f} and {round(m['first']['high'], -3):,.0f}")
L = J['bylabel']; row('labels as they should be', *(f'{v:.1f}' for v in L['right']['hours'])); row("labels of the suspect batch's run", *(f'{v:.1f}' for v in L['shuffled']['hours']))
for e in J['batch16']['shuffled']:                          # the eight messages shown are messages of that batch, with that label
    if any(r[:3] == [f'{e[1]:.1f}', f'{e[2]:.0f}', f'{e[3]:,.0f}'] for r in rows): row(f'{e[1]:.1f}', f'{e[2]:.0f}', f'{e[3]:,.0f}', 'urgent' if e[6] else 'not urgent')
o = lambda k: O[k]['200']
for name, k, d in (('healthy', 'healthy', 4), ('A, labels mixed up', 'labels shuffled', 4), ('B, dead units', 'dead units', 3)): row(name, f"{o(k)['loss']['median']:.{d}f}", f"{o(k)['right']['mean']:.0f}", f"{o(k)['all16']} of 32")
has(f"still {o('step too large')['all16']} of 32 networks", f"{o('the same, cleared')['all16']} of our 32 had all sixteen", 'all 32 after 300'); assert O['the same, cleared']['300']['all16'] == 32 and F['step too large']['learned (0.03 below)'] == 0
for a, k in (('nothing (healthy)', 'healthy'), ('step size 1.0, not 0.003', 'step too large'), ('step size 0.000003', 'step too small'), ('data sorted by label, never shuffled', 'sorted, never shuffled')): n['rows'] += 1; any(r[0] == a and r[-1] == h(k) for r in rows) or fail('NO SUCH ROW', a, h(k))
for a, k in (('never cleared', 'gradients never cleared'), ('healthy: cleared before each step', 'the same, cleared')): row(a, h(k), f"{F[k]['learned (0.03 below)']} of 32")
assert L['never cleared worse in pairs'] == 32
pc = lambda v: ', '.join(f'{100 * x:.0f}%' for x in v)
def ratio(v): return ', '.join('0' if x == 0 else f'{x:.0f}' if x > 1 else f'{x:.2f}' if x > .0125 else f'{x:.3f}' if x > 1e-3 else f'{x:.5f}' for x in v)
for a, k in (('healthy', 'healthy'), ('A, labels mixed up', 'labels shuffled'), ('B, dead units', 'dead units'), ('tiny steps', 'step too small'), ('copy', 'optimiser holds a copy'), ('huge steps', 'step too large')): row(a, *pc(I[k]['50']['silent']['median']).split(', ')); row(a, ratio(I[k]['1']['ratio']['median']), ratio(I[k]['50']['ratio']['median']))
R = J['rescue']['10']; Q = J['rescue']['200']; A = R['after']
for a, k in (('step size 0.003, 4 passes', '0.003, 4 passes'), ('step size 0.003, 16 passes', '0.003, 16 passes'), ('step size 0.03, 16 passes', '0.03, 16 passes'), ('weights and bases scaled back to their starting size, then 0.003, 4 passes', 'scaled back, 0.003, 4 passes')): row(a, f3(A[k]['held']['mean']), f"{A[k]['learned']} of 32")
row('a new start, 0.003, 4 passes', h('healthy'), f"{F['healthy']['learned (0.03 below)']} of 32"); z = [f'{v:.0f}' for v in R['size_against_start']]
has(f"were {z[0]}, {z[1]} and {z[2]} times as large", f"left {100 * R['silent']['mean']:.0f}% of the second layer silent", f"({100 * A['scaled back, 0.003, 4 passes']['silent']['mean']:.0f}% were silent at the end)", f"saved {Q['after']['0.03, 16 passes']['learned']} of 32", f"gives 0 for {100 * Q['messages_all_zero']['mean']:.0f}% of the messages", f"(With Adam: {h('never cleared, Adam')} instead of 0.303.)")
q = A['scaled back, 0.003, 4 passes']; assert sum(v >= .97 for v in map(lambda v: round(v, 2), q['all_zero_before_of_failed'])) == 5 and len(q['all_zero_before_of_failed']) == 6; has(f"middle value was {100 * q['all_zero_before_of_learned']:.0f}%")
m = R['moved_in_4_passes']; assert .01 <= min(m) and max(m) < .045
c = J['climb']; assert c['cleared_climbs'] == 0 and c['lower_when_cleared'] == 32; has(f"made {100 * c['step1'][6]:.0f}% of the second table's weights negative"); assert sum(v > .9 for v in F['step too large']['held each']) == 2 and sum(v < .53 for v in F['step too large']['held each']) == 30
e = J['equalsteps']; has(f"{e['worse']['mean']:.3f} worse, in {e['worse_pairs']} of 32 pairs", 'about once in 40'); assert abs(e['luck22'] - 1 / 40) < .001 and min(e['by_box']) > .01
t = J['twiceloss']; has(f"you get {t['correct']['mean']:.2f} on held-out", 'ends at a loss of 0.69'); eq(.69, t['own']['mean'], 2); c = J['clues']; g = sorted(c['loss_added_by_shuffling']); has(f'adds {g[-1]:.2f}, the next strongest clue only {g[-2]:.2f}'); u = c['urgent_in_use_median_below05_loss_calmloss']; assert .47 < u[1] < .52; has(f"only {100 * c['same_without_the_clue'][1]:.0f}% of them fell so low")
d = J['deep']; has(f"tried {d['of']} starts, and {d['all16']} of them learned")
k = J['leak']; p1 = lambda v: f"{100 * v['mean']:.1f}%"; row('six clues', p1(k['without right']), f3(k['without loss']['mean'])); row('with "was passed on"', p1(k['test right']), f3(k['test loss']['mean']), p1(k['use right']), f3(k['use loss']['mean'])); s = J['shares']; mean = lambda v: sum(v) / len(v); row('always "not urgent", probability of the share', f"{100 * mean(s['calm']):.1f}%", f3(mean(s['held']))); assert k['use worse than without'] == 32
for a, q in (('batch 256 and step size 0.01', 'step 0.01 and batch 256'), ('only batch 256', 'batch 256'), ('only step size 0.01', 'step 0.01')): v = P[q]['gain']['mean']; row(a, f3(P[q]['held']), f"{abs(v):.3f} {'better' if v > 0 else 'worse'}")
d = J['pairs']['two starts of the healthy run differ by']; w = s['single_run_says_better']['batch 32']; has(f"{d['mean']:.3f} apart", f"{d['high']:.3f} in the worst of our cases", f'× 4 = {w[1]}. In {w[1] - w[0]} of them', f"better in {P['batch 32']['wins']} of 32 pairs, by {P['batch 32']['gain']['mean']:.3f}", f"reach {J['steps256']['held']['mean']:.3f}", f"in {P['last base at the share']['wins']} of 32 pairs, by {P['last base at the share']['gain']['mean']:.3f}")
C = 'scores (64, 1), labels (64,)'; has(f"It is {F[C]['first']['mean']:.3f}, which is a guess", f"from {h(C)} to {h('healthy')}", f"They cost {J['unknown']['perfect_wrong']:.2f}", f"for the {J['unknown']['urgent']} urgent messages", f"Silent share: {pc(I[C]['50']['silent']['median']).replace(',', ' and')}", f"Update ratios: {ratio(I[C]['1']['ratio']['median'])} at the first step, {ratio(I[C]['50']['ratio']['median'])} at step 50", f"about {o(C)['right']['mean']:.0f} of 16 are right"); assert o(C)['all16'] == 0 and max(F['healthy']['held each']) < min(F[C]['held each'] + F['labels shuffled']['held each'])
e = J['evalmode']; has(f"first loss {F['sigmoid twice']['first']['mean']:.2f}, not 0.69", f"{e['train(), batches of 8']['held']['mean']:.2f} in batches of 8 and {e['train(), batches of 2']['held']['mean']:.2f} in batches of 2, not {e['eval()']['held']['mean']:.2f}", f"{100 * cb['right']['mean']:.0f}% right, not {100 * ca['right']['mean']:.0f}%", f"first loss {cb['first']['mean']:.2f}, not 2.30"); eq(.88, F['sigmoid twice']['first']['mean'], 2)
src = open(os.path.join(H, 'build_it.py')).read(); space = {}
for i, c in re.findall(r'# --- (\d+)\n(.*?)(?=# --- |\Z)', src, re.S):
    f = io.StringIO()
    with contextlib.redirect_stdout(f): exec(c, space)
    b = J['blocks']['b' + i]; b['code'] == c or fail('block', i, 'was changed after its output was made'); b['out'] == f.getvalue() or fail('block', i, 'prints something else'); flat(c.replace('<', '&lt;')) in page or fail('block', i, 'is not on the page')
print('checked', n, 'problems', bad); sys.exit(bool(bad))

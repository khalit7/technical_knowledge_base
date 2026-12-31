#!/usr/bin/env python3
"""Lesson 8's numbers: every number the Reading tab states about the bridge and the real answers, recomputed from
l8_numbers.json (l8_numbers.py), parts/23_js_data.js (window.LLD, the real rollouts) and grpo_step.py, then looked for
in the built page's Reading tab text. Run from src/ after build.sh: python3 check_l8.py. Exit status 1 on a problem."""
import json, math, re, html, subprocess, sys

d = json.load(open('l8_numbers.json'))
page = open('../index.html').read()
a, b = page.index('id="t-read"'), page.index('id="t-adv"')
t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page[a:b], flags=re.S)
t = html.unescape(re.sub(r'<[^>]+>', '', t)).replace('−', '-')
t = re.sub(r'\s+', ' ', t)
bad = 0


def want(label, *texts):
    """every text must appear in the Reading tab (minus signs read as '-')"""
    global bad
    for s in texts:
        if s.replace('−', '-') not in t:
            bad += 1
            print('MISSING', label, repr(s))


from decimal import Decimal, ROUND_HALF_UP
hu = lambda v, n: str(Decimal(repr(v)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))   # round half up, as the page does
f3 = lambda v: hu(v, 3)
f2 = lambda v: hu(v, 2)

# section 1: the toy, the example answer R R R D D D END
p = {'U': .1, 'D': .3, 'L': .1, 'R': .3, 'END': .2}
lp = 6 * math.log(.3) + math.log(.2)
want('toy success', '0.0441' if abs(d['toy_success'] - 0.0441) < 5e-5 else 'NO', '4.4%')
want('ln 0.3', f3(math.log(.3)), f3(3 * math.log(.3)), f3(6 * math.log(.3)), f3(math.log(.2)), f3(lp))
want('answer probability', f'{math.exp(lp):.6f}')
pf = {k: (1 - d['toy_success']) ** k for k in (8,)}
want('all 8 fail', f'{round(100 * pf[8])}%', f'= {pf[8]:.2f}')

# section 2: the reward model on problem 3 (LLD)
lld = subprocess.run(['node', '-e', "global.window={};eval(require('fs').readFileSync('parts/23_js_data.js','utf8'));"
                      "console.log(JSON.stringify(window.LLD.groups.find(g=>+g.pid===3)))"], capture_output=True, text=True).stdout
g = json.loads(lld)
r1, r7 = g['rm'][0], g['rm'][6]
pr = 1 / (1 + math.exp(-(r1 - r7)))
want('rm scores', f2(r1), f2(r7), f'σ({f2(r1)} - {f2(r7)}) = σ({f2(r1 - r7)}) = {f2(pr)}', f'-ln {f2(pr)} = {f2(-math.log(pr))}', f2(1 - pr))
want('rm caption', ', '.join(f2(x) for x in sorted([x for x, ok in zip(g['rm'], g['r']) if ok == 1], reverse=True)[2:]))
want('6 correct', '(6)', '(10)')
if sum(g['r']) != 6: bad += 1; print('problem 3 does not have 6 correct answers')

# section 3: the KL route
k = d['kl_route']
want('kl route', ' '.join(k['tokens']), f2(k['sum_logratio']), f"e{k['sum_logratio']:.2f}", f2(k['sum_penalty']))
want('kl penalties', ', '.join(f3(r['penalty']).replace('-', '-') for r in k['rows']))
want('kl returns', ', '.join(f2(v) for v in k['returns']))
want('kl first token', f"ln({k['rows'][0]['p']:.2f} / 0.3) = {math.log(k['rows'][0]['p'] / .3):.2f}")
want('about 240 times', f"about {round(math.exp(k['sum_logratio']), -1):.0f} times")

# section 4: the group of 4, the first-token step, the training runs
gr = d['group']
want('group', '0.25', '0.1875', '0.433', '-0.577', '+1.732')
out = open('grpo_step.out').read()
for v in ('0.096', '0.248', '0.083', '0.383', '0.191', '0.289', '-0.144'):
    if v not in out: bad += 1; print('grpo_step.out lacks', v)
want('rloo', '-0.333', '4/3')
tr = d['train']
want('training', *(f3(tr['succ_mean'][i]) for i in (20, 50, 100, 200)))
want('uniform blocks', ', '.join(hu(100 * v, 0) + '%' for v in tr['uniform_blocks20']))
want('real group', '0.375', '0.484', '+1.291', '-0.775')

# section 7: the lenient checker
le = d['lenient']
want('lenient', *(f3(le['true_mean'][i]) for i in (50, 100, 200)), *(f3(le['lenient_mean'][i]) for i in (0, 50, 100, 200)))
want('passes through d4', f"{100 * le['lenient_mean'][0]:.1f}%")

# the code shown in section 4 is the script's
src = open('grpo_step.py').read()
shown = src[src.index("tokens = ['U'"):src.index('show = lambda')].strip()
code = html.unescape(re.search(r'<pre class="code">(tokens = .*?)</pre>', page, re.S).group(1)).strip()
if shown != code: bad += 1; print('the code in section 4 differs from grpo_step.py')

# real data: problem 3's reward-model numbers, answer 7's KL, the critic stand-in, the checkers (l8_numbers.json 'real', LLD)
r = d['real']
want('real rm', f"{r['auc'] * 100:.0f}%", '6 correct times 10 wrong', f"{r['rm_wrong_above_correct_in_group3']} of {r['pairs_in_group3']}",
     f"{r['groups']} problems, {r['uniform_groups']} gave a group of 16 with no correct answer", f"{r['n_correct']} correct and {r['n_wrong']} wrong")
want('checkers', *(f"passes {r[k]}" for k in ('pass_strict', 'pass_last', 'pass_any')), f"passes {r['any_not_strict']} answers the strict one fails")
want('rm mean of the 16', f2(sum(g['rm']) / 16))
fe = json.loads(subprocess.run(['node', '-e', "global.window={};eval(require('fs').readFileSync('parts/23_js_data.js','utf8'));"
                                "const f=window.LLD.feat[1];console.log(JSON.stringify({lr:f.lr,toks:f.toks,v0:f.vrm[0]}))"], capture_output=True, text=True).stdout)
kl7, end7 = sum(fe['lr']), fe['lr'][-1]
ret7 = r7 - 0.02 * kl7
want('answer 7 kl', f"{kl7:.1f}", f"{end7:.1f} of the {kl7:.1f}", f"add {kl7 - end7:.1f}", f"come to {f2(-0.02 * kl7)}",
     f"{f2(r7)} - {f2(0.02 * kl7)} = {f2(ret7)}", f"is about {f2(fe['v0'])}", f"about +{ret7 - fe['v0']:.1f}")
cv = json.loads(subprocess.run(['node', '-e', "global.window={};eval(require('fs').readFileSync('parts/23_js_data.js','utf8'));"
                                "const f=window.LLD.feat[1];console.log(JSON.stringify({c:f.cuts,v:f.vrm}))"], capture_output=True, text=True).stdout)
late = [v for c, v in zip(cv['c'], cv['v']) if c >= 97]
want('critic from token 97', f"expects about {hu(min(late), 1)} to {hu(max(late), 1)}", f"about {hu(min(late), 1)} to {hu(max(late), 1)} from the 97th token on")
lr7 = fe['lr']
G7 = [r7 - 0.02 * sum(lr7[t:]) for t in range(96, len(lr7))]   # every token from the 97th on
G7m = [r7 - 0.02 * sum(lr7[t:]) for t in range(96, 225)]         # the 97th to the 225th
want('answer 7 returns to token 225', f"{f2(min(G7m))} to {f2(max(G7m))} up to the 225th")
want('answer 7 late returns', f"about {f2(min(G7))} to {f2(max(G7))}")
want('unrounded rm', f"{f3(r1)} and {f3(r7)}")
want('trained success and penalties', f"{hu(100 * k['success_trained'], 1)}% of the time", f"value is about {f2(k['values'][0])}: {f3(k['success_trained'])}", f"1 - {f2(-k['sum_penalty'])} = {f2(k['returns'][0])} and its advantage {f2(k['returns'][0])} - {f2(k['values'][0])} = {f2(k['advantages'][0])}", f"pay {f2(k['success_trained'] - k['values'][0])} in penalties")
want('grpo /4', '+1.155 / 4 = +0.289')
if len(fe['toks']) != 242 or fe['toks'][-1] != '<|im_end|>': bad += 1; print('answer 7 is not the 242-token answer ending in <|im_end|>')

n29 = json.loads(subprocess.run(['node', '-e', "global.window={};eval(require('fs').readFileSync('parts/23_js_data.js','utf8'));let n=0,l=0;"
    "for(const g of window.LLD.groups)g.r.forEach((r,i)=>{if(g.any[i]&&!r){n++;if(!g.last[i])l++}});console.log(JSON.stringify([n,l]))"], capture_output=True, text=True).stdout)
want('29 and 23', f"passes {n29[0]} answers the strict one fails; {n29[1]} of them end on some other number")

# section 3: the exact values and advantages on the greedy route
want('values', ', '.join(f2(v) for v in k['values']), ', '.join(f2(v) for v in k['advantages']))
want('lenient late uniform', f"{hu(100 * min(le['uniform_blocks20'][-3:]), 0)} to {hu(100 * max(le['uniform_blocks20'][-3:]), 0)}%")

# the checker code shown in section 5 is rollouts_lib.py's, comments aside
strip = lambda c: [l.split('  #')[0].rstrip() for l in c.strip().splitlines() if l.strip()]
lib = open('rollouts/rollouts_lib.py').read()
shown5 = strip(html.unescape(re.search(r'<pre class="code" style="font-size:12px">(.*?)</pre>', page, re.S).group(1)))
for ln in shown5:
    if ln not in lib: bad += 1; print('section 5 code line not in rollouts_lib.py:', ln)

# section 2: same-prompt pairs over all ten problems, recomputed from the rollouts
ex = json.load(open('inputs/rollouts_extract.json'))
sw = sn = 0
for gg in ex['groups']:
    for i, a_ in enumerate(gg['r']):
        for j, b_ in enumerate(gg['r']):
            if a_ == 1 and b_ == 0:
                sn += 1; sw += 1 if gg['rm'][i] > gg['rm'][j] else 0.5 if gg['rm'][i] == gg['rm'][j] else 0
want('same-prompt pairs', f"{round(100 * sw / sn)}%, {sw:g} of {sn}")

# sections 1 and 3 (2026-12-23): J, its nudges and slopes, and the RLHF iteration, recomputed here in plain NumPy from the stored start
import numpy as np
w = json.load(open('rlhf_walk.json')); q = w['J']
want('J by length', '0.000146 each: 0.0029 together', *(f"{q['wins'][k][0]:,}" for k in ('8', '9', '10')), *(hu(float(q['wins'][k][1]), 4) for k in ('8', '9', '10')))
want('J nudges', f"rises to {q['nudged_half']['R']:.4f}", f"falls to {q['nudged_half']['END']:.4f}", f"from 0.30 to {.3 * math.exp(.5) / (.7 + .3 * math.exp(.5)):.2f}")
want('J slopes', f"+{q['grad'][3]:.4f} for R and for D, {q['grad'][0]:.4f} for U and for L, {q['grad'][4]:.4f} for END", f"succeeds {100 * q['after_first'][3]:.2f}% of the time")
if max(abs(x - y) for x, y in zip(q['grad'], q['fd'])) > 1e-7: bad += 1; print('the slopes differ from finite differences')
tk = np.array([['U', 'D', 'L', 'R', 'END'].index(x) for x in w['tok']]); ro = np.array(w['row']); z = np.array(w['z0']); v = np.array(w['v0']); n = len(tk); ends = {w['n1'] - 1, n - 1}
sm = lambda z: np.exp(z - z.max(1, keepdims=True)) / np.exp(z - z.max(1, keepdims=True)).sum(1, keepdims=True)
lo = np.log(sm(z)[ro, tk]); rw = np.array(w['score']) - 0.1 * (lo - np.log(np.array([.1, .3, .1, .3, .2])[tk]))
tg = np.array([rw[m:next(e for e in sorted(ends) if e >= m) + 1].sum() for m in range(n)]); ad = tg - v[ro]
rat = []
for _ in range(5):
    P = sm(z); rh = P[ro, tk] / np.exp(lo); rat.append(rh); gz = np.zeros_like(z); gv = np.zeros_like(v)
    for m in range(n):
        if not ((ad[m] > 0 and rh[m] > 1.2) or (ad[m] < 0 and rh[m] < .8)): gz[ro[m]] += ad[m] * rh[m] * (np.eye(5)[tk[m]] - P[ro[m]]) / n
        gv[ro[m]] += (tg[m] - v[ro[m]]) / n
    if _ < 4: z = z + 5.0 * gz; v = v + 2.0 * gv
for lab, x, y in (('rewards', rw, w['rew']), ('advantages', ad, w['adv']), ('targets', tg, w['target']), ('critic', v, w['V1']), *((f'ratios after {i}', rat[i], w['ratio'][i]) for i in range(5))):
    if np.abs(x - np.array(y)).max() > 1.01e-4: bad += 1; print('walk differs from the NumPy recomputation:', lab)
want('walk prose', f"= {rw[0]:.2f}. Row 8", f"= +{rw[7]:.2f}. Row 12 is a small bonus, +{rw[11]:.2f}", f"{tg[0]:.2f} - {w['v0'][0]:.2f} = +{ad[0]:.2f}", f"{tg[8]:.2f} - {w['v0'][0]:.2f} = {ad[8]:.2f}",
     f"share one ratio, {rat[4][0]:.2f}", f"from {w['v0'][0]:.2f} to {v[0]:.2f}, on the way to its two targets there, {tg[0]:.2f} and {tg[8]:.2f}",
     f"{100 * w['success'][1]:.1f}% of the time instead of {100 * w['success'][0]:.1f}%", f"from {w['objective'][0]:.3f} to {w['objective'][1]:.3f}")
if [i + 1 for i, c in enumerate(w['flat'][4]) if c] != [6, 7, 12, 13]: bad += 1; print('the flat rows changed')
want('one full GRPO step', f"from {d['toy_success']:.4f} to {d['one_step_success_after']:.4f}", f"all {sum(d['group']['lengths'])} tokens")

# section 4 (2026-12-31): the GRPO iteration, recomputed in plain NumPy
w = json.load(open('grpo_walk.json')); T = ['U', 'D', 'L', 'R', 'END']; toy = np.array([.1, .3, .1, .3, .2])
tk = np.array([T.index(x) for r in w['routes'] for x in r]); an_ = np.array([i for i, r in enumerate(w['routes']) for _ in r]); ln = np.array([len(r) for r in w['routes']])
pre = [tuple(r[:m]) for r in w['routes'] for m in range(len(r))]; un = list(dict.fromkeys(pre)); ro = np.array([un.index(x) for x in pre])
sc = np.array(w['score']); A = (sc - sc.mean()) / sc.std(); ad = A[an_]; z = np.tile(np.log(toy), (len(un), 1)); rf = np.log(toy)[tk]
for i in range(3):
    P = sm(z); l = np.log(P[ro, tk]); rh = np.exp(l - rf); kl = np.exp(rf - l) - 1 - (rf - l); fl = ((ad > 0) & (rh > 1.2)) | ((ad < 0) & (rh < .8))
    for lab, x, y in (('ratio', rh, w['ratio'][i]), ('kl', kl, w['kl'][i]), ('first row', P[0], w['first'][i])):
        if np.abs(x - np.array(y)).max() > 1.01e-4: bad += 1; print('grpo walk differs from the NumPy recomputation:', lab, i)
    if fl.tolist() != w['flat'][i]: bad += 1; print('grpo walk: flat tokens differ', i)
    gz = np.zeros_like(z)
    for m in range(len(tk)): gz[ro[m]] += ((0 if fl[m] else ad[m] * rh[m]) - .1 * (1 - np.exp(rf[m] - l[m]))) / 4 * (np.eye(5)[tk[m]] - P[ro[m]])
    if i == 0:   # the first step is the one by hand
        if np.abs(gz[0] - np.array([0, -.1443, -.1443, .2887, 0])).max() > 1e-4: bad += 1; print('grpo walk: step 1 is not the step by hand')
    z = z + gz
if not (all(w['flat'][1][m] == (an_[m] == 2) for m in range(len(tk)))): bad += 1; print('grpo walk: after step 1 the flat tokens are not exactly answer 3')
lose = [w['flat'][2][m] for m in range(len(tk)) if an_[m] != 2]
sl = sum(A[i] / ln[i] * ((w['routes'][i][0] == 'R') - .3) for i in range(4)) / 4
want('grpo walk prose', f"one ratio, {w['ratio'][1][0]:.2f}", f"from 0.30 to {w['first'][1][3]:.2f} and back to {w['first'][2][3]:.2f}", f"from {w['J'][0]:.4f} to {w['J'][1]:.4f} with the first step and to {w['J'][2]:.4f}",
     f"all {len(tk)} tokens of it", f"{sum(lose)} of the failures' {len(lose)} tokens", f"all {len(lose)} others down", f"logit is {sl:.3f} instead of +0.289", f"(0.173 - 0.289) / 4 = {(A[2] / 10 + A[0] / 2) / 4:.3f}", f"they add +{-.3 * (A / ln).sum() / 4:.3f}", f"1.732 / 10 = {A[2] / 10:.3f}", f"0.577 / 2 = {-A[0] / 2:.3f}")

print('check_l8:', 'ok' if not bad else f'{bad} problems')
sys.exit(1 if bad else 0)

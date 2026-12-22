"""The lesson's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" ~/kb_data/mlf/venv/bin/python -B src/check_numbers.py
1. every "a × b + c = e" chain written in digits on the Reading tab is worked out again, at its printed precision;
2. the tables are compared with out/*.json (compute.py) or worked out here by hand;
3. facts that the text states in words are asserted, and the printed code and output must be the real ones (rerun here).
The Advanced tab has its own checks: recompute.py, check_wd.py, check_core.mjs, check_page.mjs, check_stages.mjs."""
import contextlib, html, io, itertools, json, math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(H, '../../src/world'))
built = open(os.path.join(H, '../index.html')).read(); built = built[built.index('id="t-read"'):built.index('id="t-adv"')]
raw = re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>', ' ', built, flags=re.S); raw = re.sub(r'<sup>(.*?)</sup>', lambda m: '^' + re.sub(r'<[^>]+>', '', m.group(1)), raw)
clean = lambda t: re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', re.sub(r'[ \u00a0]+', ' ', t).replace('−', '-').replace('²', '^2'))
page = clean(html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div|h\d|summary)\b)', '\n<', raw)))); R, FA, B = (json.load(open(os.path.join(H, 'out', n + '.json'))) for n in ('results', 'facts', 'blocks'))
bad = 0; done = dict(chains=0, rows=0, facts=0); f = lambda v, d=3: f'{v:.{d}f}'; pc = lambda v, d=1: f'{100 * v + 1e-9:.{d}f}%'


def fail(*a):
    global bad
    bad += 1; print(*a)


num = r'\(?-?\d+(?:\.\d+)?\)?(?:\^\d+)?'
for line in page.split('\n'):
    for m in re.finditer(rf'(?<![\w.%]){num}(?: [×/+-] {num})+(?: = {num}(?: [×/+-] {num})*)* = ([+-]?\d+(?:\.\d+)?)', line):
        *L, r = m.group(0).split(' = '); d = len(r.partition('.')[2])
        for e in L:
            if e.count('(') != e.count(')'): continue
            v = eval(e.replace('×', '*').replace('^', '**')); done['chains'] += 1
            if abs(v - float(r)) > .5 * 10 ** -d + 6e-4 * (d >= 3): fail('ARITHMETIC', m.group(0), 'is', v)
tables = [[[clean(html.unescape(re.sub(r'<[^>]+>', '', c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, flags=re.S)] for t in re.findall(r'<table.*?</table>', raw, flags=re.S)]


def row(first, *cells):
    done['rows'] += 1
    if not any(r and r[0] == first and r[1:1 + len(cells)] == [str(c) for c in cells] for t in tables for r in t): fail('ROW NOT ON PAGE', first, cells, [r for t in tables for r in t if r and r[0] == first])


def has(*ss):
    for s in ss:
        done['facts'] += 1
        if s not in page: fail('NOT ON PAGE', s)


def so(ok, what):
    done['facts'] += 1
    if not ok: fail('NOT TRUE', what)


M, C, E = R['methods'], R['curve'], FA['passes']; sm = lambda z: 1 / (1 + math.exp(-z)); T = {json.dumps(t[0]): t for t in R['tune']}
# the puzzle
row('the 300 training messages', pc(C['train_acc'][-1]), f(C['train'][-1])); row('8000 new messages', pc(C['acc'][-1]), f(C['held'][-1])); has(pc(M['share']['acc'])); row('new messages, without any network: always give the average share of urgent ones', pc(M['share']['acc']), f(M['share']['loss']))
so(int(np.argmin(C['held'])) == 13 and f(C['held'][13]) == '0.389', 'best mean pass 14'); so(M['share']['beats'] == 26, '26 of 30 worse'); has('In 26 of the 30'); so(6 * 440 + 440 + 440 * 440 + 440 + 441 == 197561, 'size')
# 1
OM = json.load(open(os.path.join(H, 'out/odd.json')))['mean']; x = OM['nothing, pass 1']; row('1 pass', pc(x[1], 0), pc(x[0], 0), pc(x[2], 0)); so([pc(v) for v in OM['sides']] == ['3.6%', '2.8%'], 'answers that changed side'); so([f(v) for v in OM['nothing, pass 60'][4:7]] == ['0.253', '0.040', '0.082'] and np.allclose(E['0']['sizes'][:2], [.237, .028], atol=6e-4), 'three tables'); so([round(v, 1) for v in (40 * -.1, 40 * .1, 40 * .2)] == [-4, 4, 8] and pc(sm(4), 0) == '98%', 'two messages')
Z = (1, 2, 4, 8); ok = lambda z: math.log1p(math.exp(-z)); no = lambda z: math.log1p(math.exp(z)); row('how sure (sigmoid)', *(f'{100 * sm(z):.0f}%' for z in Z[:3]), pc(sm(8), 2)); row('price if right', *(f(ok(z)) for z in Z[:3]), f(ok(8), 4)); row('price if wrong', *(f(no(z)) for z in Z[:3]), f(no(8), 4))
row('loss, 99 of 100 right (training)', *(f(.99 * ok(z) + .01 * no(z)) for z in Z)); row('loss, 85 of 100 right (new)', *(f(.85 * ok(z) + .15 * no(z)) for z in Z))
for e, h in (('14', 13), ('60', 59)): x = E[e]; row(e, pc(x['right']), f(x['score_mean'], 1), f(x['part_right']), f(x['part_wrong']), f(C['held'][h])); row(e + ' passes', pc(x['likely_fitted'], 0 if e == '14' else 1), pc(x['unlikely_fitted'], 0), pc(OM[f'nothing, pass {e}'][2], 0))
a, b = E['14'], E['60']; has(f"cheaper by {f(a['part_right'] - b['part_right'])}", f"dearer by {f(float(f(b['part_wrong'])) - float(f(a['part_wrong'])))}"); so(round(b['unlikely']) == 27, '27 unlikely')
so(f(E['0']['sizes'][2], 3) in ('0.027', '0.028') and f(b['sizes'][2]) == '0.082' and 2.8 < b['sizes'][2] / E['0']['sizes'][2] < 3.2, 'last table three times'); D = json.loads(open(os.path.join(H, 'parts/70_js_rg_data.js')).read().split('window.RGD=')[1].rstrip().rstrip(';'))
q = [m['q'] for m in D['msgs']]; so([round(v[13], 2) for v in q] == [.81, .36, .59] or [f(v[13], 2) for v in q] in (['0.81', '0.36', '0.58'], ['0.81', '0.36', '0.59']), 'three messages at 14'); so([v[59] for v in q] == [.997, .005, .981], 'three messages at 60')
# 2
W = {p[0]: p[1] for p in R['patience']}; so([f(W[k]) for k in (1, 3)] == ['0.444', '0.434'] and all(.431 <= W[k] < .4325 for k in (5, 10, 20)), 'patience'); so((min(R['stop']), max(R['stop'])) == (1, 33), 'passes 1 to 33'); so(f(np.mean([min(s['held']) for s in R['shops']])) == '0.402', 'best pass known')
has(f(M['nothing on 240']['loss']), f(M['stop']['loss']), f(M['stop, again on 300']['loss'])); so(all(s['held'][k - 1] < s['held'][-1] for s, k in zip(R['shops'], R['stop'])), 'better in all 30')
v = [.52, .47, .44, .45, .43, .46, .44, .47]; best = 9; w = 0; out = []
for x in v: w = 0 if x < best else w + 1; best = min(best, x); out.append(w)
row('passes without a new best', *out)
# 3 and 4
for l, a_, b_ in ((.1, '1.818', '0.182'), (1, '1.000', '0.020')): so(f(2 / (1 + l)) == a_ and f(.02 / (.01 + l)) == b_, 'L2'); 
row('L2', '1.818', '0.182'); row('L1', '1.9', '0'); row('pull of L2: 0.1 × weight', '0.2', '0.1', '0.01', '0.001', '0'); LO = lambda a, b: .5 * (a - 2) ** 2 + .005 * (b - 2) ** 2; so(f(LO(1.9, 0)) == '0.025' and f(LO(1.8, .1)) == '0.038' and min((LO(1.9 - b, b), b) for b in np.linspace(0, 1.9, 1901))[1] == 0, 'corner'); c = math.hypot(2 / 1.1, .02 / .11); so(f(c) == '1.827' and f(LO(c, 0)) == '0.035' and f(LO(2 / 1.1, .02 / .11)) == '0.033' and f(c - 2 / 1.1) == '0.009', 'circle')
# 5
for l, s in ((.01, '99.7%'), (1, '74%'), (10, '5%')): so(s == f'{100 * (1 - .001 * l) ** 300:.{1 if l < 1 else 0}f}%', 'kept')
for l in (None, .01, 1, 3, 10, 30, 100): t = T[json.dumps({} if l is None else {'decay': l})]; row(str(l or 0), f(t[8]), f(t[1]), pc(t[3]), f(t[6], 2 if l == 100 else 1))
from collections import Counter
ch = Counter(json.loads(c).get('decay') for c in R['chosen']['decay']); so(ch == {10: 22, 30: 6, 3: 2}, 'chosen decay')
row("0.01 (PyTorch's default)", '0.003', '99.7%', '100'); row('1', '0.3', '74%', '1'); row('10', '3', '5%', '0.1')
P_ = R['pairs']; TW, R2 = (json.load(open(os.path.join(H, 'out', n + '.json'))) for n in ('twoweights', 'round2'))
for l, c_ in ((1, '1'), (3, '0.333'), (10, '0.1')): w = TW[f'noise 1, decay {l}']; row(str(l), c_, *(f(v) for v in w['w'])); so(w['lower'] == 32 and .59 < w['step'][1] < .62 and .59 < w['w'][1] * l < .62, 'b under AdamW')
e = np.array(R2['rare']['each']); so(all(.25 < (e[:, i] * e[:, i + 3]).sum() / (e[:, i] ** 2).sum() < .35 for i in (0, 4)), 'about three tenths of both effects'); so(pc(.99 ** 64, 0) == '53%' and f(.64 / math.sqrt(64 * .01 * .99 + .64 ** 2), 2) == '0.63', 'batches without b'); so(f(math.sqrt(64 * .01 * .99 + .64 ** 2), 2) == '1.02', 'usual number of b messages'); so(13 <= P_['divided < stop, again on 300'] <= 18 and 13 <= 30 - P_['drop < divided'] <= 18 and min(P_[k] for k in ('decay < drop', 'decay < stop, again on 300', 'decay < divided')) == 28, 'about half; at least 28'); q = R2['false']; has(f"({f(q['mean'][3])} against {f(q['mean'][1])} with"); so(q['lower_divided'] == 4 and f(q['mean'][1]) == f(M['divided']['loss']), 'false change divided'); so(R2['picked'][1][2] == 1 and pc(R2['picked'][1][1], 0) == '99%', 'B is urgent by the rule')
X = R['steps']['300, decay 1, 600 passes']; has(f"{f(X['loss'])} against {f(T[json.dumps({'decay': 10})][1])}"); so(sum(u > v for u, v in zip(X['each'], T[json.dumps({'decay': 10})][5])) == 30, 'decay 1 for longer: worse in all')
# 6
h, w = (1, 3, 2, 4), (.5, -1, 2, .25); S = [2 * sum(m * x * y for m, x, y in zip(k, h, w)) for k in itertools.product((0, 1), repeat=4)]; so((min(S), max(S), sum(S) / 16) == (-6, 11, 2.5), 'masks'); F = FA['forgot']; so(F['worse'] == 30, 'worse in every shop'); has(f"{f(F['eval'])} with eval() and {f(F['train'])} without")
row('held-out loss', f(C['held'][-1]), *(f(T[json.dumps({'drop': d})][1]) for d in (.1, .3, .5, .7, .8, .9))); so([pc(OM[k + ', pass 60'][0], 0) for k in ('nothing', 'decay 10', 'drop 0.7')] == ['91%', '33%', '36%'] and [pc(v, 0) for v in OM['decay 10, pass 60'][1:3]] == ['96%', '23%'], 'odd labels'); t = T['{"drop": 0.5}']; so((f(t[6], 1), f(t[8])) == ('3.7', '0.171'), 'dropout scores')
# 7 and 8
P = R['pairs']; so(f(sm(-7 + .35 * 14 + 3 + .3), 2) == '0.77' and f(sm(.5 - .8 * 14 + .3), 5) == '0.00003', 'the rule'); g = lambda c, r: T[json.dumps(dict(swap=c, rate=r))]; row('length and earlier messages (label survives)', 'a quarter', f(g([0, 5], .25)[1]), pc(g([0, 5], .25)[3])); row('all', f(g([0, 5], 1.)[1]), pc(g([0, 5], 1.)[3])); row('account age (label may be wrong)', 'a quarter', f(g([3], .25)[1]), pc(g([3], .25)[3]))
for k in ([0, 5], [3]): row('half', f(g(k, .5)[1]), pc(g(k, .5)[3]))
so(R['fewer right than nothing']['age'] == [30, 30], 'account age: fewer right in all'); has(f(M['swap']['loss'])); so(R['chosen']['ten, decay'].count(1) == 24 and 60 * math.ceil(3000 / 64) == 2820, 'ten: decay 1'); so(f(R['trees 60']) == '0.306', 'trees'); so(f(T['{"swap": [3], "rate": 0.25}'][6], 1) == '4.1', 'score size'); has(f(M['jitter']['loss']), f"The loss was {f(M['clues deleted']['loss'])}", f"better in all {R['pairs']['swap all < clues deleted']} shops")
for n, k, tries in (('no brake', 'nothing', '1'), ('early stopping, then trained again on 300', 'stop, again on 300', '60 passes'), ('dropout', 'drop', '9'), ('scores divided at the end, no brake', 'divided', '9'), ('weight decay', 'decay', '9'), ('weight decay and dropout together', 'both', '9'), ('changed copies (section 7)', 'swap', '9')): row(n, tries, f(M[k]['loss']), f(M[k]['sd']), pc(M[k]['acc']))
has(f"{f(M['small']['loss'])} ({pc(M['small']['acc'])} right)", f"{f(M['trees']['loss'])} ({pc(M['trees']['acc'])} right)", f"{f(M['ten']['loss'])} without a brake and {f(M['ten, decay']['loss'])} with weight decay ({pc(M['ten, decay']['acc'])} right)")
P = R['pairs']; so([P[k] for k in ('decay < drop', 'decay < stop, again on 300', 'decay < divided', 'both < decay', 'ten, decay < decay', 'trees < decay', 'divided < stop, again on 300')] == [28, 29, 28, 6, 30, 29, 18] and P['drop < divided'] == 14, 'pairs'); so(all(M[k]['beats'] == 30 for k in ('decay', 'drop', 'both', 'swap', 'stop, again on 300')), 'every brake in every shop')
S6 = R['steps']; has(f"({f(S6['3000, decay 1, 6 passes']['loss'])} against {f(S6['3000, decay 10, 6 passes']['loss'])})"); so(R['3000, 6 passes: 1 < 10'] == 30 and 6 * math.ceil(3000 / 64) == 282, '3,000 messages, 6 passes'); B2 = R['two brakes']; so((B2['3 and 0.3'], B2['10 and 0.3']) == (29, 4), 'two brakes'); has(*(f"({f(T[json.dumps({'decay': d})][1])} to {f(T[json.dumps({'decay': d, 'drop': .3})][1])})" for d in (3, 10))); so(6 * 8 + 8 + 8 * 8 + 8 + 9 == 137, 'small network'); dr = Counter(json.loads(c).get('drop') for c in R['chosen']['drop']); so(all(t[1] > T[json.dumps({'decay': 10})][1] for t in R['tune'] if 'decay' in t[0] and 'drop' in t[0]), 'no pair beats decay 10'); so(dr[.7] + dr[.8] + dr[.9] == 22, 'dropout mostly 0.7 to 0.9')
has(f"{f(FA['best']['loss_here'])} and {pc(FA['best']['accuracy_here'])}")
so(all(a < min(M[k]['each'][i] for k in ('decay', 'drop', 'both', 'swap', 'stop, again on 300', 'divided')) for i, a in enumerate(M['ten, decay']['each'])), 'more messages beat every brake')
# the printed code: rerun
for k, c in B.items():
    o = io.StringIO()
    with contextlib.redirect_stdout(o): exec(compile(c['code'], k, 'exec'), {})
    so(o.getvalue() == c['out'], 'output of block ' + k); so(clean(html.unescape(c['code'].strip())) in page, 'code on page'); so(clean(c['out'].strip()) in page, 'output on page')
print(done, 'problems', bad); sys.exit(1 if bad else 0)

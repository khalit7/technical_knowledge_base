"""Run by build.sh. Without arguments: writes parts/50_js_ts_data.js (what the figures need of runs/results.json).
With "code": copies stdin to stdout and fills the @@slots@@: tables, static figures, measured numbers, the printed code and the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{H}/runs/results.json')); F, D, C = R['final'], R['paired'], R['curves']
f3 = lambda x: f'{x + 1e-9:.3f}'; sg = lambda x: ('−' if x < 0 else '+') + f'{abs(x) + 1e-9:.3f}'; pl = lambda x: ('−' if x < 0 else '') + f'{abs(x) + 1e-9:.3f}'
def fix(s): return s.replace('−0.000', '0.000').replace('+0.000', '0.000')
rng = lambda x: fix(f'{sg(x[0])} ({pl(x[1])} to {pl(x[2])})'); esc = lambda s: html.escape(s, quote=False)
if sys.argv[1:] != ['code']:
    last = {k: v[-1]['searches'] for k, v in C.items()}
    d = {'last': last, 'first': {k: C[k][0]['searches'] for k in ('a2', 'b2')}, 'rewards': R['one step']['rewards'], 'adv': R['one step']['advantage'],
         'brisco': {k: R['brisco'][k] for k in ('searches', 'plain', 'plain_advantage', 'both_advantage', 'coverage')}, 'answers': R['brisco']['answers']}
    open(f'{H}/parts/50_js_ts_data.js', 'w').write('// written by src/build_data.py from src/runs/results.json; do not edit by hand\nwindow.TSD=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n'); sys.exit()
row = lambda cells, on=0: f'<tr{" class=on" if on else ""}><td>{cells[0]}</td>' + ''.join(f'<td class="n">{x}</td>' for x in cells[1:]) + '</tr>'
rows = lambda L: '\n'.join(L)
src = open(f'{H}/runs/loss.py').read().split('# --- shown on the page\n')[1].split('# --- end of what is shown')[0].strip('\n'); src = re.sub(r'(#.*)$', r'<span class="c">\1</span>', esc(src), flags=re.M)
h = R['by hand']; e = R['early']['plain, steps 0 to 4']; s = R['shown']; t = json.load(open(f'{H}/reading_time.json'))
names = {'p1': 'plain reward, run 1', 'a2': 'plain reward, run 2', 'b1': 'coverage reward, run 1', 'b2': 'coverage reward, run 2'}
slot = {'READ': t['read'], 'ADV': t['adv'], 'CODE': src, 'OUT': esc(open(f'{H}/runs/loss_out.txt').read().strip('\n')), 'AFTER_BY': str(s['b1']['by_model']), 'AFTER_ALL': f"{s['b1']['total'] - s['b1']['prompt']:,}",
 'T_BEFORE': rows([row(['one search first, by the program', 1, F['base rag3']['both'], f3(F['base rag3']['f1'][0])]), row(['the model decides, with the tool', f"{F['base tool']['searches']:.2f}", F['base tool']['both'], f3(F['base tool']['f1'][0])], 1)]),
 'T_HAND': rows(row([n, f"{r:.1f}".replace('0.0', '0'), pl(r - h['mean']), f"{'−' if a < 0 else '+'}{abs(a):.2f}"], n == 'A') for n, r, a in zip('ABCD', h['reward'], h['advantage'])),
 'T_EARLY': rows(row([lab, f"{e[k]['n']:,}", f"{100 * e[k]['tagged']:.0f}%", f"{e[k]['reward']:.2f}", f"{'−' if e[k]['advantage'][0] < 0 else '+'}{abs(e[k]['advantage'][0]):.2f}"], k == '2+') for k, lab in (('0', 'no search'), ('1', 'one search'), ('2+', 'two or more'))),
 'T_RUNS': rows(row([names[r], f"{F[r + ' tool']['searches']:.1f}", F[r + ' tool']['both'], f3(F[r + ' tool']['f1'][0]), f3(F[r + ' rag3']['f1'][0])], r == 'b1') for r in ('p1', 'a2', 'b1', 'b2'))}
# ---- the two runs side by side (section 1)
def turn(x, i, turns):
    if x['role'] == 'assistant':
        q = re.search(r'"query": "(.*?)"\}', x['text'])
        return f'<div class="ts-tx model"><div class="k">The model <span>{"asks for a search" if q else "answers"}</span></div><div class="b">{esc(q[1]) if q else esc(x["text"]).replace(chr(10), "<br>")}</div></div>'
    res, rest = x['text'].split('\n\n', 1); P = []
    for ln in res.split('\n'):
        ti, tx = re.match(r'\[\d\] (.*?): (.*)', ln).groups(); tx = esc(tx).replace('named in honor of John Williams Gunnison', 'named in honor of <span class="ts-br">John Williams Gunnison</span>').replace('(November 11, 1812', '(November 11, <span class="ts-br">1812</span>')
        P.append(f'<details{" open" if "ts-br" in tx and i < 4 else ""}><summary>{esc(ti)}</summary>{tx if "ts-br" not in tx else cut(tx)}</details>')
    left = re.search(r'\((.*?)\.', rest)[1]
    return f'<div class="ts-tx search"><div class="k">The search <span>returns</span></div>{"".join(P)}</div><div class="ts-tx"><div class="k">The program <span>adds the question again, and: "{esc(left)}"</span></div></div>'
def cut(x):   # the sentences around the marked words are enough
    S = re.split(r'(?<=[a-z\)]\.) (?=[A-Z])', x); k = next(i for i, z in enumerate(S) if 'ts-br' in z); return ('... ' if k else '') + S[k] + (' ...' if k + 1 < len(S) else '')
col = lambda k, lab: f'<div><div class="h">{lab}</div>' + ''.join(turn(x, i, s[k]['turns']) for i, x in enumerate(s[k]['turns'])) + '</div>'
slot['F_ROLL'] = '<div class="ts-two">' + col('base', 'Before: wrong') + col('b1', 'After: right') + '</div>'
# ---- the masked try (section 3)
g, m = R['hand']['segments'], R['mask']; B = []
for x in g:
    me = x['in_loss']; q = re.search(r'"query": "(.*?)"\}', x['text']); ti = re.findall(r'\[\d\] (.*?):', x['text'])
    txt = (f'asks for: {esc(q[1])}' if q else esc(re.sub(r'<\|im_end\|>', '', x['text']).strip())) if me else 'paragraphs: ' + ', '.join(map(esc, ti[:3])) + '; the question again'
    B.append(f'<div class="ts-tx {"model" if me else "search"}"><div class="k">{x["tokens"]} tokens <span>{"the model, mask 1" if me else "search and program, mask 0"}</span></div><div class="b">{txt}</div></div>')
bar = lambda a, b, fmt: f'<div class="on"><span>the model</span><span class="t"><i style="width:{100 * a / max(a, b):.1f}%"></i></span><span class="v">{fmt(a)}</span></div><div><span>search, program</span><span class="t"><i style="width:{100 * b / max(a, b):.1f}%"></i></span><span class="v">{fmt(b)}</span></div>'
slot['F_MASK'] = ''.join(B) + '<p class="ts-res"><b>Tokens</b></p><div class="ts-bars">' + bar(m['model']['tokens'], m['harness']['tokens'], str) + '</div><p class="ts-res"><b>Surprise, added up</b></p><div class="ts-bars">' + bar(m['model']['sum'], m['harness']['sum'], lambda v: f'{v:.0f}') + '</div>'
# ---- section 6: dots with ranges; section 7: when the pair was complete
def dots(L, lo=.35, hi=.62, W=400, h=54, l=14, r=14):
    X = lambda v: l + (W - l - r) * (v - lo) / (hi - lo); H = len(L) * h + 34; z = ''
    for v in (.35, .4, .45, .5, .55, .6): z += f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="4" y2="{H - 28}" stroke="var(--line)"/><text x="{X(v):.1f}" y="{H - 10}" text-anchor="middle" font-size="15" fill="var(--mute)">{v:.2f}</text>'
    for i, (n, (m, a, b), on) in enumerate(L):
        y = i * h + 20; c = 'var(--c1)' if on else 'var(--c5)'
        z += f'<text x="{l}" y="{y}" font-size="14" font-weight="600">{n}</text><line x1="{X(a):.1f}" x2="{X(b):.1f}" y1="{y + 16}" y2="{y + 16}" stroke="{c}" stroke-width="3"/><circle cx="{X(m):.1f}" cy="{y + 16}" r="6" fill="{c}"/><text x="{X(b) + 8:.1f}" y="{y + 21}" font-size="14" font-weight="{700 if on else 400}">{f3(m)}</text>'
    return f'<div class="hl"><svg viewBox="0 0 {W} {H}" style="width:100%;max-width:500px;height:auto;display:block" role="img" aria-label="F1 with ranges">{z}</svg></div>'
slot['F_BASE'] = dots([(lab, F[k]['f1'], k == 'b1 tool') for k, lab in (('b1 rag3', 'one search, 3 paragraphs'), ('b1 rag6', 'one search, 6 paragraphs'), ('b1 rag12', 'one search, 12 paragraphs'), ('b1 tool', 'its own four searches, up to 12')) if k in F])
G = R['gaming b1']['distribution']; tot = sum(G.values()); done = {1: G['3'], 2: G['2'], 3: G['1'], 4: R['gaming b1']['questions_with_both'] - G['3'] - G['2'] - G['1']}
slot['F_GAME'] = '<div class="ts-bars" style="--g:150px">' + ''.join(f'<div><span>after search {k}</span><span style="display:flex;gap:3px">' + ''.join(f'<i style="flex:1;height:15px;border-radius:3px;background:var(--c{1 if j <= k else 5})"></i>' for j in range(1, 5)) + f'</span><span class="v"><b>{n}</b></span></div>' for k, n in done.items()) + '</div><p class="ts-res">The number at the right: how many questions.</p>'
# ---- Advanced
lab = {'none': 'no search', 'rag3': 'one search, 3 paragraphs', 'rag6': 'one search, 6', 'rag12': 'one search, 12', 'tool': 'its own searches'}; who = {'base': 'untrained', **names}
slot['T_ALL'] = rows(row([f"{who[k.split()[0]]}: {lab[k.split()[1]]}", f"{f3(v['f1'][0])} ({f3(v['f1'][1])} to {f3(v['f1'][2])})", v['right'], f"{v['searches']:.2f}" if 'tool' in k else ('0' if 'none' in k else '1'), v['both'], f"{v['tokens']:,}", f"{100 * v['tagged']:.0f}%"], k == 'b1 tool') for w in who for m_ in lab if (k := f'{w} {m_}') in F for v in [F[k]])
P_ = ['b1 tool minus b1 rag3', 'b1 tool minus b1 rag6', 'b1 tool minus b1 rag12', 'b2 tool minus b2 rag3', 'b2 tool minus b2 rag6', 'p1 tool minus p1 rag3', 'p1 tool minus p1 rag6', 'a2 tool minus a2 rag3', 'b1 tool minus base rag3', 'b1 tool minus base rag12', 'b1 tool minus p1 rag6', 'b1 tool minus p1 rag12', 'p1 rag3 minus base rag3', 'a2 rag3 minus base rag3', 'b1 rag3 minus base rag3', 'b2 rag3 minus base rag3', 'base tool minus base rag3']
nm = lambda k: f"{who[k.split()[0]]}, {lab[k.split()[1]]}"
slot['T_PAIR'] = rows(row([f"{nm(k.split(' minus ')[0])}, minus {nm(k.split(' minus ')[1])}", rng(D[k]['f1']), rng(D[k]['bridge']), rng(D[k]['comparison'])]) for k in P_ if k in D)
slot['T_COST'] = rows(row([names[r], c['steps'], f"{c['seconds_per_step']:.0f} s", c['minutes'], f"{c['peak_gb']:.0f} GB"]) for r in ('p1', 'a2', 'b1', 'b2') for c in [R['cost'][r]])
page = sys.stdin.read()
for k, v in slot.items(): page = page.replace(f'@@{k}@@', v)
page = re.sub(r'@@F:([\w ]+)@@', lambda x: f3(F[x[1]]['f1'][0]), page); page = re.sub(r'@@K:([\w ]+)\|(\w+)@@', lambda x: f"{F[x[1]][x[2]]:,}", page)
page = re.sub(r'@@D:([\w ]+)(?:\|(\w+))?@@', lambda x: rng(D[x[1]][x[2] or 'f1']), page); page = re.sub(r'@@P:(\w+)@@', lambda x: rng(R['planned'][x[1]]['f1']), page)
sys.stdout.write(page)

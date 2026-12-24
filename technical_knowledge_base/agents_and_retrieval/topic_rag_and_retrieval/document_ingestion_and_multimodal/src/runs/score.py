"""Step 4. Counts everything of PLAN.md: paragraph survival, cells kept, numbers that are not on the page, answers and their kinds, search, seconds. Intervals: bootstrap over papers.
Writes out.json (numbers), rows.json in the large folder (one row per question). CPU. Usage: python score.py"""
import collections, sys
import numpy as np
from common import *
P = [p for p in load('pages.json') if p['set'] == 'test']; Q = [(p, q) for p in P for q in p['questions']]; ids = [q['id'] for _, q in Q]; paper = np.array([p['paper'] for p, _ in Q]); A = load('answers_one.json') | (load('answers_searched.json') if os.path.exists(path('answers_searched.json')) else {}); S = load('search.json'); O = {}
R = {(r, v): load(f'read/{r}_{v}.json') for r in READERS for v in VERSIONS}
G = np.unique(paper); IDX = [np.flatnonzero(paper == g) for g in G]; rng = np.random.default_rng(0); DRAW = rng.integers(0, len(G), (10000, len(G)))
def interval(d):
    """Mean over the questions, 95% range when the papers are drawn again."""
    d = np.asarray(d, float); s = np.array([d[i].sum() for i in IDX]); n = np.array([len(i) for i in IDX]); b = s[DRAW].sum(1) / n[DRAW].sum(1); return {'mean': round(float(d.mean()), 4), 'low': round(float(np.percentile(b, 2.5)), 4), 'high': round(float(np.percentile(b, 97.5)), 4)}
# the count of the page
O['pages'] = len(P); O['papers'] = len(G); O['questions'] = len(Q); pars = [(p, s) for p in P for s in p['paragraphs']]; O['paragraphs'] = len(pars); O['reading'] = {}
def ungrid(t): return re.sub(r'</?[A-Za-z!][^<>]*>', ' ', t.replace('|', ' '))   # real tags only: in "<50% of the patients" the sign is text
def strip_marks(t): return re.sub(r'<sup>.*?</sup>|\[\d+(?:[-\u2013, ]+\d+)*\]|\$\^\{[^}]*\}\$', ' ', t)
rows = {i: {} for i in ids}
for k in [('truth', '')] + list(R):
    T = {p['id']: p['truth'] if k[0] == 'truth' else R[k][p['id']]['text'] for p in P}; name = ' '.join(k).strip(); st = {i: set(shingles(words(ungrid(strip_marks(t))))) | set(shingles(words(ungrid(t)))) for i, t in T.items()}; c = [coverage(s, st[p['id']]) for p, s in pars]
    gr = {i: tables(t) for i, t in T.items()}; kept = [cell_kept(gr[p['id']], q) for p, q in Q]; nums = {i: collections.Counter(numbers(ungrid(t))) for i, t in T.items()}
    signed = {i: collections.Counter('-' + re.sub(r',(?=\d{3}(\D|$))', '', x.rstrip('.,')) for x in re.findall(r'(?<!\S)-\s?(\d+(?:[.,]\d+)*)', norm(ungrid(t)))) for i, t in T.items()}   # amendment 7: "g | -0.33" and "g -0.33" hold a minus, not a hyphen
    flat = {i: norm(ungrid(t)) for i, t in T.items()}
    def listed(p, q): v = norm(q['value']); return bool(re.fullmatch(r'\d+(, \d+)+', v)) and bool(re.search(r'(?<![\d.,])' + v.replace(', ', ',') + r'(?![.,]?\d)', flat[p['id']]))   # "27, 30, 33" written as "27,30,33"
    def there(p, q): n = collections.Counter(numbers(q['value'])); return listed(p, q) or all(max(nums[p['id']][x], signed[p['id']][x]) >= m for x, m in n.items())
    pres = [there(p, q) for p, q in Q]; O['reading'][name] = {'paragraphs': {'whole': sum(x >= .9 for x in c), 'damaged': sum(.5 <= x < .9 for x in c), 'lost': sum(x < .5 for x in c)}, 'cell kept': sum(kept), 'value somewhere': sum(pres), 'empty pages': sum(not T[p['id']].strip() for p in P), 'characters per page': round(np.mean([len(t) for t in T.values()]))}
    for i, a, b in zip(ids, kept, pres): rows[i][name] = {'kept': a, 'somewhere': b}
    if k[0] != 'truth':
        layer = {p['id']: set(x.lstrip('-') for x in numbers(p['layer'])) | set(x.lstrip('-') for x in numbers(p['truth'])) for p in P}; bad = {}
        for p in P:
            L = layer[p['id']]; glued = re.sub(r'\D', '', p['layer']); bad[p['id']] = [x for x in (y.lstrip('-') for y in numbers(ungrid(strip_marks(T[p['id']])))) if len(re.sub(r'\D', '', x)) >= 2 and x not in L]
        tot = sum(len([x for x in numbers(ungrid(T[p['id']])) if len(re.sub(r'\D', '', x)) >= 2]) for p in P); O['reading'][name]['numbers not on the page'] = {'count': sum(map(len, bad.values())), 'of': tot, 'pages with one': sum(bool(b) for b in bad.values())}; save(f'notthere_{k[0]}_{k[1]}.json', {i: b for i, b in bad.items() if b})
        sec = [x['seconds'] for i, x in R[k].items() if 'seconds' in x]; O['reading'][name]['seconds per page, median'] = round(float(np.median(sec)), 4)
        if k[0] in ('lighton', 'qwen'): O['reading'][name]['batched seconds per page'] = round(load(f'read/{k[0]}_{k[1]}_clock.json')['batched seconds per page'], 3); O['reading'][name]['cut off'] = sum(R[k][p['id']]['stopped'] != 'stop' for p in P); O['reading'][name]['tokens per page, median'] = int(np.median([R[k][p['id']]['tokens'] for p in P])); O['reading'][name]['picture tokens, median'] = int(np.median([R[k][p['id']]['prompt_tokens'] for p in P]))
# answers
grid = {p['id']: collections.Counter() for p in P}
for p in P:
    for r in p['grid']['body']:
        for x in r: grid[p['id']][' '.join(numbers(x))] += 1
def kind(p, q, a):
    n = numbers(a)
    if n == numbers(q['value']): return 'right'
    if a.lower().startswith('not found') or not n: return 'not found'
    if ' '.join(n) in grid[p['id']]: return 'another cell'
    here = set(numbers(p['layer'])) | set(numbers(p['truth'])); return 'other text of the page' if all(x in here for x in n) else 'not on the page'
OK = {}; LO = {}; O['answers'] = {}
def loose(q, a): n, v = numbers(a), numbers(q['value']); return bool(n) and n == v[:len(n)]          # not in the plan: the first number(s) of the cell count too (37.6 for 37.6 (4.8))
for k, a in A.items():
    ks = [kind(p, q, a[q['id']]['answer']) for p, q in Q]; OK[k] = np.array([x == 'right' for x in ks], float); O['answers'][k] = {'right': int(OK[k].sum()), 'share': interval(OK[k]), 'kinds': dict(collections.Counter(ks)), 'prompt tokens, median': int(np.median([a[i]['prompt_tokens'] for i in ids]))}
    LO[k] = np.array([loose(q, a[q['id']]['answer']) for p, q in Q], float); O['answers'][k]['right, loose'] = int(LO[k].sum())
    for i, x in zip(ids, ks): rows[i].setdefault(k, {}).update(answer=a[i]['answer'], kind=x)
def pair(a, b): return {'a': int(OK[a].sum()), 'b': int(OK[b].sum()), 'fixed': int(((OK[b] == 1) & (OK[a] == 0)).sum()), 'broken': int(((OK[b] == 0) & (OK[a] == 1)).sum()), 'b minus a': interval(OK[b] - OK[a]), 'b minus a, loose': interval(LO[b] - LO[a])}
O['planned'] = {f'{b} - {a}': pair(a, b) for a, b in [('truth', f'{r} {v}') for r in READERS for v in VERSIONS] + [('pypdf digital', 'docling digital')] + [(f'qwen {v}', f'lighton {v}') for v in VERSIONS] + [(f'docling {v}', f'lighton {v}') for v in VERSIONS] + [('truth', 'truth html')] + [('truth, searched', f'{r} {v}, searched') for r in READERS for v in VERSIONS] if a in OK and b in OK}
# does a kept cell make a right answer?
O['answers by what survived'] = {}
for k in O['reading']:
    t = collections.defaultdict(lambda: [0, 0])
    for i, ok in zip(ids, OK[k]): r = rows[i][k]; s = 'cell kept' if r['kept'] else 'value, not in its place' if r['somewhere'] else 'value gone'; t[s][0] += int(ok); t[s][1] += 1
    O['answers by what survived'][k] = {s: v for s, v in t.items()}
O['search'] = {}
for k, h in S.items(): f = [h[i][:1] == [p['id']] for i, (p, _) in zip(ids, Q)]; t = [p['id'] in h[i][:3] for i, (p, _) in zip(ids, Q)]; O['search'][k] = {'first': sum(f), 'in three': sum(t), 'nothing returned': sum(not h[i] for i in ids)}
# the page that the lesson follows, counted by itself; pages on which a reader wrote less than half of the text
F = next(p for p in P if p['id'] == 'PMC4059661'); O['the page'] = {}; O['less than half written'] = {}
for k in list(R):
    n = ' '.join(k); t = R[k][F['id']]['text']; st = set(shingles(words(ungrid(strip_marks(t))))) | set(shingles(words(ungrid(t)))); O['the page'][n] = {'paragraph shares': [round(coverage(s, st), 3) for s in F['paragraphs']], 'cells': [rows[q['id']][n]['kept'] for q in F['questions']], 'answers': [A[n][q['id']]['answer'] for q in F['questions']]}
    O['less than half written'][n] = sum(len(R[k][p['id']]['text']) < .5 * len(p['truth']) for p in P)
O['the page']['truth answers'] = [A['truth'][q['id']]['answer'] for q in F['questions']]
# seconds of Docling on the graphics card, first 30 test pages
for v in VERSIONS:
    if os.path.exists(path(f'read/docling_{v}_gpuclock.json')): O['reading'][f'docling {v}']['seconds on the card, median of 30'] = round(float(np.median([x['seconds'] for x in load(f'read/docling_{v}_gpuclock.json').values()])), 3)
if os.path.exists(path('page_image.json')):
    I = load('page_image.json'); O['page pictures'] = {}
    for v in VERSIONS:
        x = I[v]; O['page pictures'][v] = {k: x[k] for k in x if k not in ('many', 'one')}
        for n in ('many', 'one'): f = np.array([x[n][i][0] == p['id'] for i, (p, _) in zip(ids, Q)], float); O['page pictures'][v][n] = {'first': int(f.sum()), 'in three': sum(p['id'] in x[n][i][:3] for i, (p, _) in zip(ids, Q))}; OK[f'{n} {v}'] = f
        O['page pictures'][v]['many minus one, first'] = interval(OK[f'many {v}'] - OK[f'one {v}'])
        b = np.array([S[f'lighton {v}'][i][:1] == [p['id']] for i, (p, _) in zip(ids, Q)], float); O['page pictures'][v]['many minus words over LightOnOCR text, first'] = interval(OK[f'many {v}'] - b)
O['figures'] = {'first': {k: v['first'] for k, v in O['search'].items() if '+' not in k}, 'paragraphs': {k: list(v['paragraphs'].values()) for k, v in O['reading'].items()}, 'cells': {k: v['cell kept'] for k, v in O['reading'].items()}, 'answers': {k: O['answers'][k]['right'] for k in O['reading']}, 'kinds': {k: O['answers'][k]['kinds'] for k in O['reading']}, 'survived': O['answers by what survived']}
O['pages log'] = load('pages_log.json'); json.dump(O, open(f'{HERE}/out.json', 'w'), indent=1); save('rows.json', rows)
for k, v in O['reading'].items(): print(k, v)
for k, v in O['answers'].items(): print(k, v)
for k, v in O['planned'].items(): print(k, v)
print(O['answers by what survived']); print(O['search'])

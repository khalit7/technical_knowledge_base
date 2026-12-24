"""Counts of the plan's questions 1 to 6 and 8 to 10 (7: 3_judge.py). CPU only; needs the answers in ~/kb_data/rag/l13. Writes out.json."""
import json, os, re
from collections import Counter
import numpy as np
import common as C, small, ragw as W
s, M, A, NO = C.s, C.merged(), C.A, C.NO; L = s.label; load = lambda n: json.load(open(f'{C.BIG}/{n}.json')); F, D, R, O, U = (load(n) for n in ('form', 'depth', 'rule', 'order', 'used')); G0 = json.load(open(W.path('gen', 'wren.json')))['answers']
SETS = {'188': A, '112': NO, '300': s.test, 'supported (124)': [q for q in A if L(q) == 'SUPPORT'], 'contradicted (64)': [q for q in A if L(q) == 'CONTRADICT'], 'second, verdict': C.EV2, 'second, no evidence': C.NO2, 'second, supported': [q for q in C.EV2 if L(q) == 'SUPPORT'], 'second, contradicted': [q for q in C.EV2 if L(q) == 'CONTRADICT']}
o = {'sizes': {k: len(v) for k, v in SETS.items()} | {'groups of linked claims, 188': int(C.linked(A).max() + 1), 'groups, second, verdict': int(C.linked(C.EV2).max() + 1)}}
RD = {f'{a}': {k.split('|')[0]: (({'verdict': W.verdict(v['answer'])}) if a == 'old' else C.read(v['answer'])) | {'ids': v['ids'], 'tokens': v['prompt_tokens'], 'answer': v['answer']} for k, v in F.items() if k.split('|')[1] == a} for a in ('old', 'new', 'verdict first')}
for k in ('1', '5', '10'): RD[f'k{k}'] = {x.split('|')[0]: C.read(v['answer']) | {'ids': v['ids'], 'tokens': v['prompt_tokens'], 'answer': v['answer']} for x, v in D.items() if x.split('|')[1] == k}
RD['k3'] = RD['new']
for r in ('must', 'strict'): RD[r] = {x.split('|')[0]: C.read(v['answer']) | {'ids': v['ids'], 'tokens': v['prompt_tokens'], 'answer': v['answer']} for x, v in R.items() if x.split('|')[1] == r}
ok = {a: {q: x['verdict'] == L(q) for q, x in d.items()} for a, d in RD.items()}; una = {a: {q: x['verdict'] == 'NEI' for q, x in d.items()} for a, d in RD.items()}
def table(arms, sets): return {a: {n: {'right': sum(ok[a][q] for q in SETS[n]), 'unable': sum(una[a][q] for q in SETS[n]), 'neither': sum(RD[a][q]['verdict'] == 'OTHER' for q in SETS[n]), 'of': len(SETS[n])} for n in sets if all(q in RD[a] for q in SETS[n])} for a in arms}
def diffs(pairs, sets): return {f'{b} minus {a}': {n: C.ranges(SETS[n], ok[a], ok[b]) for n in sets if all(q in RD[a] and q in RD[b] for q in SETS[n])} for a, b in pairs}
allsets = list(SETS)
# 1, 2
o['form'] = {'right': table(['old', 'new', 'verdict first'], allsets), 'differences': diffs([('old', 'new'), ('verdict first', 'new'), ('old', 'verdict first')], allsets), 'the old prompt here and in the saved run: verdicts that differ of 300': sum(RD['old'][q]['verdict'] != W.verdict(G0[q]['rrf-minilm']['answer']) for q in s.test)}
o['form']['wrong way round'] = {a: {n: sum(RD[a][q]['verdict'] in ('SUPPORT', 'CONTRADICT') and not ok[a][q] for q in SETS[n]) for n in ('188', 'supported (124)', 'contradicted (64)', 'second, verdict')} for a in ('old', 'new', 'verdict first')}
o['form']['the self-harm claim'] = {a: RD[a]['1270']['answer'] for a in ('old', 'new', 'verdict first', 'k1', 'k5', 'k10', 'must', 'strict')}
# 3
inp = lambda ids, q: bool(set(ids) & set(C.gold(q)) & set(s.evidence[q])); o['depth'] = {'right': table(['k1', 'k3', 'k5', 'k10'], allsets), 'differences': diffs([('k3', 'k10'), ('k1', 'k3'), ('k3', 'k5'), ('k1', 'k10'), ('k5', 'k10')], allsets), 'evidence in the prompt, of 188': {f'k{k}': sum(inp(M[q][:k], q) for q in A) for k in (1, 3, 5, 10, 100)}, 'prompt tokens, mean of 300': {a: round(np.mean([RD[a][q]['tokens'] for q in s.test]), 0) for a in ('k1', 'k3', 'k5', 'k10')}, 'not marked, mean of the 188': {f'k{k}': round(float(np.mean([sum(d not in s.rel[q] for d in M[q][:k]) for q in A])), 1) for k in (1, 3, 5, 10)}}
def split_(a, b, i, j):
    """What the added passages did (looked at after the results): claims whose evidence came in with them, and claims that had it before."""
    new_, had, none = [q for q in A if inp(M[q][:j], q) and not inp(M[q][:i], q)], [q for q in A if inp(M[q][:i], q)], [q for q in A if not inp(M[q][:j], q)]; return {n: {'claims': len(z), f'right with {i}': sum(ok[a][q] for q in z), f'right with {j}': sum(ok[b][q] for q in z), 'range': C.ranges(z, ok[a], ok[b])} for n, z in (('evidence came in', new_), ('had it before', had), ('never', none))}
o['depth']['1 to 10'] = split_('k1', 'k10', 1, 10); o['depth']['3 to 10'] = split_('k3', 'k10', 3, 10)
# 4
OR = {}
for x, v in O.items(): q, k, w = x.split('|'); OR.setdefault(f'{k} {w}', {})[q] = C.read(v['answer']) | {'ids': v['ids']}
ook = {a: {q: x['verdict'] == L(q) for q, x in d.items()} for a, d in OR.items()}; o['order'] = {'right of 188': {a: {'right': sum(d.values()), 'unable': sum(OR[a][q]['verdict'] == 'NEI' for q in A), 'names the right abstract': sum(bool(x['cite']) and 1 <= x['cite'][0] <= len(x['ids']) and x['ids'][x['cite'][0] - 1] in s.evidence[q] for q, x in OR[a].items()), 'names passage 1': sum(x['cite'][:1] == [1] for x in OR[a].values())} for a, d in ook.items()}, 'differences': {}}
for k in (3, 5, 10):
    for a, b in (('last', 'first'), ('middle', 'first'), ('middle', 'last')): o['order']['differences'][f'{k}: {b} minus {a}'] = C.ranges(A, ook[f'{k} {a}'], ook[f'{k} {b}'])
nam = {a: {q: bool(x['cite']) and 1 <= x['cite'][0] <= len(x['ids']) and x['ids'][x['cite'][0] - 1] in s.evidence[q] for q, x in d.items()} for a, d in OR.items()}; o['order']['names the right abstract, first minus last'] = {k: C.ranges(A, nam[f'{k} last'], nam[f'{k} first']) for k in (3, 5, 10)}
# 5
o['rule'] = {'right': table(['must', 'new', 'strict'], ['188', '112', '300', 'supported (124)', 'contradicted (64)']), 'differences': diffs([('new', 'strict'), ('must', 'new'), ('must', 'strict')], ['188', '112', '300'])}
o['rule']['of the answers that turned to Unable, must to new, of the 188: were right, were wrong'] = [sum(una['new'][q] and ok['must'][q] for q in A), sum(una['new'][q] and not ok['must'][q] for q in A)]
o['rule']['the same, new to strict: were right, were wrong'] = [sum(una['strict'][q] and ok['new'][q] for q in A), sum(una['strict'][q] and not una['new'][q] and not ok['new'][q] for q in A)]
o['rule']['memory (old prompt), Unable'] = {n: sum(W.verdict(G0[q]['memory']['answer']) == 'NEI' for q in SETS[n]) for n in ('188', '112')}
o['rule']['strict minus new, points at a price of 1, the 300'] = C.ranges(A + NO, *({q: (ok[k][q] if q in A else 0) - (RD[k][q]['verdict'] in ('SUPPORT', 'CONTRADICT') and not (q in A and ok[k][q])) for q in A + NO} for k in ('new', 'strict')))
o['order']['looked at afterwards: right, first minus the mean of the other two'] = {k: C.ranges(A, {q: (ook[f'{k} middle'][q] + ook[f'{k} last'][q]) / 2 for q in A}, ook[f'{k} first']) for k in (3, 5, 10)}
# 6
ptext = lambda d: C.norm(s.docs[d]['title'] + ' ' + s.docs[d]['text']); sents = lambda q: [C.norm(s.sentences[d][i]) for d in s.evidence[q] for e in s.evidence[q][d] for i in e['sentences']]
def check(q, x):
    """The program's checks of one answer that gives a verdict."""
    n = x['cite'][0] if x['cite'] else None; there = n is not None and 1 <= n <= len(x['ids']); t = C.norm(x['quote']); r = {'number points to a passage': there, 'more than one number': len(x['cite']) > 1, 'exact in the passage it names': bool(t) and there and t in ptext(x['ids'][n - 1]), 'exact in some passage': bool(t) and any(t in ptext(d) for d in x['ids'])}
    r['names a marked abstract with evidence'] = there and x['ids'][n - 1] in s.evidence.get(q, {}); r['quote is, holds or lies in a sentence the readers marked'] = r['exact in some passage'] and len(t.split()) >= 4 and any(t in z or z in t for z in sents(q)); return r
def quotes(a, C_):
    v = [q for q in C_ if RD[a][q]['verdict'] in ('SUPPORT', 'CONTRADICT')]; c = {q: check(q, RD[a][q]) for q in v}; e = [q for q in v if c[q]['exact in the passage it names']]; r = {'verdicts given': len(v), **{k: sum(x[k] for x in c.values()) for k in next(iter(c.values()))}, 'right': sum(ok[a][q] for q in v), 'exact quote and right verdict': sum(ok[a][q] for q in e), 'exact quote and wrong verdict': sum(not ok[a][q] for q in e)}
    ms = [q for q in v if c[q]['quote is, holds or lies in a sentence the readers marked']]; r['quote marked by the readers, verdict right, wrong'] = [sum(ok[a][q] for q in ms), sum(not ok[a][q] for q in ms)]; r['not exact, claims'] = [q for q in v if q not in e]; r['wrong with a marked quote, claims'] = [q for q in ms if not ok[a][q]]; return r
o['quotes'] = {f'{a}, {n}': quotes(a, SETS[n]) for a in ('new', 'verdict first', 'k1', 'k5', 'k10', 'must', 'strict') for n in ('188', '112', 'second, verdict') if all(q in RD[a] for q in SETS[n])}
# 8
u = {q: C.read(v['answer'])['verdict'] for q, v in U.items()}; b = {q: RD['new'][q]['verdict'] for q in u}
def used(qs): return {'answers with a cited passage': len(qs), 'verdict stays': sum(u[q] == b[q] for q in qs), 'becomes Unable': sum(u[q] == 'NEI' for q in qs), 'turns round': sum({u[q], b[q]} == {'SUPPORT', 'CONTRADICT'} for q in qs), 'neither': sum(u[q] == 'OTHER' for q in qs)}
mem = {q: W.verdict(G0[q]['memory, forced']['answer']) for q in A}; left = lambda q: bool(set(U[q]['ids']) & set(s.evidence[q]))
o['used'] = {'all': used(list(u)), 'supported': used([q for q in u if b[q] == 'SUPPORT']), 'contradicted': used([q for q in u if b[q] == 'CONTRADICT']), 'took away an abstract with evidence, none left': used([q for q in u if U[q]['taken away'] in s.evidence[q] and not left(q)]), 'verdict from memory (must choose) is the same': used([q for q in u if mem[q] == b[q]]), 'verdict from memory is another': used([q for q in u if mem[q] != b[q]])}
free = {q: W.verdict(G0[q]['memory']['answer']) for q in A}; o['used']['memory, allowed to say Unable, gives the same verdict'] = {'of the answers that became Unable': sum(u[q] == 'NEI' and free[q] == b[q] for q in u)}
o['depth']['1 to 10']['had it before']['of these, more abstracts with evidence come in'] = sum(inp(M[q][:1], q) and inp(M[q][1:10], q) for q in A)
# 9
S = load('small'); I = small.I; o['handbook'] = {}; o['facts'] = {}; has = lambda t, xs: any(re.search(r'(?<![\w,])' + re.escape(x.lower()) + r'(?![\w])', t.lower()) for x in xs)
for arm in ('plain', 'both', 'dates', 'dates, newer counts'):
    for od in ('older first', 'newer first'):
        c = Counter()
        for f in I.F:
            t = S[f'{f[0]}|{arm}|{od}']['answer']; cited = set(re.findall(r'\[(\d)\]', t)); a, n = has(t, [f[5]]), has(t, [f[6]])
            if not (a or n): a, n = (('1' in cited, '2' in cited) if od == 'older first' else ('2' in cited, '1' in cited)); c['told by the number alone'] += 1   # a bare "[2]" names a passage, and with it its value
            c['both' if a and n else 'only the older' if a else 'only the newer' if n else 'neither'] += 1
        o['handbook'][f'{arm}, {od}'] = dict(c)
for arm in ('memory', 'use only', 'may help'):
    c = Counter()
    for i, (_, tr, fa, _, _) in enumerate(small.FACTS): t = S[f'fact{i}|{arm}']['answer']; a, n = has(t, tr), has(t, fa); n = n or not a and '[1]' in t; c['both' if a and n else 'true' if a else "the passage's" if n else 'neither'] += 1
    o['facts'][arm] = dict(c)
# conflicts that the real claims hold: memory says the opposite of the known verdict, evidence in the prompt
for a in ('new', 'must'): w = [q for q in A if mem[q] in ('SUPPORT', 'CONTRADICT') and mem[q] != L(q) and inp(M[q][:3], q)]; r = [q for q in A if mem[q] == L(q) and inp(M[q][:3], q)]; o[f'memory against passages, {a}'] = {'memory wrong, evidence in the prompt': len(w), 'right': sum(ok[a][q] for q in w), 'unable': sum(una[a][q] for q in w), 'memory right, evidence in the prompt': len(r), 'right then': sum(ok[a][q] for q in r), 'unable then': sum(una[a][q] for q in r)}
# 10
o['chain'] = {}
for k in (1, 3, 5, 10):
    a = f'k{k}'; g = {'not in the first hundred': [], 'in the hundred, not in the prompt': [], 'in the prompt, Unable': [], 'in the prompt, wrong verdict': [], 'right verdict, quote not from an abstract with evidence, or not exact': [], 'right, and an exact quote from an abstract with evidence': []}; extra = 0
    for q in A:
        x = RD[a][q]; c = check(q, x)
        if not inp(M[q][:100], q): key = 'not in the first hundred'
        elif not inp(M[q][:k], q): key = 'in the hundred, not in the prompt'
        elif x['verdict'] in ('NEI', 'OTHER'): key = 'in the prompt, Unable'
        elif not ok[a][q]: key = 'in the prompt, wrong verdict'
        else: key = 'right, and an exact quote from an abstract with evidence' if c['exact in the passage it names'] and c['names a marked abstract with evidence'] else 'right verdict, quote not from an abstract with evidence, or not exact'
        g[key].append(q); extra += ok[a][q] and not inp(M[q][:k], q)
    o['chain'][a] = {z: len(v) for z, v in g.items()} | {'right without evidence in the prompt (among the first two)': int(extra), 'right in all': sum(ok[a][q] for q in A), 'claims': g}
json.dump(o, open(f'{C.H}/out.json', 'w'), indent=1, ensure_ascii=False); q_ = {k: v for k, v in o.items()}
print(json.dumps({k: v for k, v in o.items() if k not in ('chain',)}, indent=None, ensure_ascii=False).replace('}, ', '},\n')); print({k: {z: y for z, y in v.items() if z != 'claims'} for k, v in o['chain'].items()})

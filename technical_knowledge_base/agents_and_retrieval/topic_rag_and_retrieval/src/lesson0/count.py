"""Counts everything lesson 0 says that is not already in ../world/numbers.json: out/l0.json. CPU only.  python -B count.py"""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import ragw as W, invented as I
from collections import Counter
s = W.scifact(); G = json.load(open(W.path('gen', 'wren.json')))['answers']; A = set(s.answerable); out = {'scifact': {}, 'invented': {}}
def one(q, k):
    a = G[q][k]; v = W.verdict(a['answer']); rel = set(s.rel[q]); named = [a['ids'][i - 1] for i in W.cited(a['answer']) if 1 <= i <= len(a['ids'])]
    return {'v': v, 'right': v == s.label(q), 'found': bool(rel & set(a['ids'])), 'names': bool(named), 'names a marked one': bool(rel & set(named))}
R = {q: one(q, 'bm25') for q in s.test}; M = {q: W.verdict(G[q]['memory']['answer']) for q in s.test}; S = out['scifact']
on = [R[q] for q in A]; S['found and right, found and not, missed and right, missed and not'] = [sum(r['found'] == f and r['right'] == g for r in on) for f, g in ((1, 1), (1, 0), (0, 1), (0, 0))]
S['found, not right: unable or wrong'] = dict(Counter(r['v'] == 'NEI' and 'unable' or 'wrong verdict' for r in on if r['found'] and not r['right']))
S['missed: what wren said'] = dict(Counter('right' if r['right'] else 'unable' if r['v'] == 'NEI' else 'wrong verdict' for r in on if not r['found']))
vd = [r for r in on if r['v'] in ('SUPPORT', 'CONTRADICT')]; S['on the 188, verdicts, of them name a passage by number, of them a marked one'] = [len(vd), sum(r['names'] for r in vd), sum(r['names a marked one'] for r in vd)]
rt = [r for r in on if r['right']]; S['on the 188, right, of them name a passage by number, of them a marked one'] = [len(rt), sum(r['names'] for r in rt), sum(r['names a marked one'] for r in rt)]
S['unable: memory on the 188, on the 112; BM25 on the 188, on the 112'] = [sum(M[q] == 'NEI' for q in A), sum(M[q] == 'NEI' for q in s.test if q not in A), sum(R[q]['v'] == 'NEI' for q in A), sum(R[q]['v'] == 'NEI' for q in s.test if q not in A)]
J = json.load(open('out/invented.json'))
for how in J['claims'][0]['answers']:
    ver = 1 if how == 'note changed' else 0; c = Counter(); found = right_named = 0
    for r in J['claims']:
        a = r['answers'][how]; v = W.verdict(a['answer']); lab = 'SUPPORT' if r['agrees with version'] == ver else 'CONTRADICT'
        c['right' if v == lab else 'unable' if v == 'NEI' else 'other' if v == 'OTHER' else 'wrong'] += 1; c['said ' + v] += 1
        f = r['note'] in a['ids']; found += f; right_named += v == lab and any(a['ids'][i - 1] == r['note'] for i in W.cited(a['answer']) if 1 <= i <= len(a['ids']))
    out['invented'][how] = {'of': len(J['claims']), **c, 'the note in the prompt': found, 'right and names the note by number': right_named}
flip = Counter()
for r in J['claims']: flip[W.verdict(r['answers']['note']['answer']) + ' > ' + W.verdict(r['answers']['note changed']['answer'])] += 1
out['invented']['verdict with the first note > with the changed note'] = dict(flip)
S['self-harm (claim 1270) on the full library, word for word'] = {k: {'titles': [s.docs[d]['title'] for d in G['1270'][k]['ids']], 'answer': G['1270'][k]['answer']} for k in ('memory', 'memory, forced', 'bm25', 'marked')}
# the 20 open questions: does the answer give the handbook's value, say that it does not know, or state something else?
import re
first = {f[0]: f[5] for f in I.F}; DECLINES = re.compile(r'\bI do not know\b|not (specified|detailed|mentioned)|does not (specify|contain)|do not contain|none of the provided', re.I)
for how in ('memory', 'memory, may decline', 'note', 'note missing'):
    c = Counter(); other = []
    for q in J['questions']:
        a = q['answers'][how]['answer']; k = 'declines' if DECLINES.search(a) else 'right' if re.search(r'\b' + re.escape(first[q['note']]) + r'\b', a) else 'states something else'
        c[k] += 1; other += [q['note'] + ': ' + a] if k == 'states something else' else []
    out['invented']['open questions, ' + how] = {'of': len(J['questions']), **c, 'the note in the prompt': sum(q['note'] in q['answers'][how]['ids'] for q in J['questions']), 'something else': other}
json.dump(out, open('out/l0.json', 'w'), indent=1); print(json.dumps(out, indent=1))

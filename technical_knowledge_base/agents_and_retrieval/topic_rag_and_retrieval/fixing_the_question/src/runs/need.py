"""Section 6 of PLAN.md: does wren know when it does not know? Its "memory" or "search" against its verdict from memory (world runs, it must choose). Writes out/need.json"""
from common import *
s, S = sets(); A = answers('need'); w = json.load(open(W.path('gen', 'wren.json')))['answers']; out = {}
for g in ('188',):
    for v in ('memory', 'search'):
        c = [i for i in S[g] if A['need|' + i].strip().lower().startswith(v)]; ok = lambda k: sum(W.verdict(w[i][k]['answer']) == s.label(i) for i in c)
        out[f'{g}, says {v}'] = {'claims': len(c), 'right from memory, must choose': ok('memory, forced'), 'right with bm25, must choose': ok('bm25, forced'), 'right with the marked abstracts, must choose': ok('marked, forced')}
c = [i for i in S['300'] if i not in set(S['188'])]; out['112 without a verdict, says memory'] = sum(A['need|' + i].strip().lower().startswith('memory') for i in c)
write('need', out); print(json.dumps(out, indent=0))

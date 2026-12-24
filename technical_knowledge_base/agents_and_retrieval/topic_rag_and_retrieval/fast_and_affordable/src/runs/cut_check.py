"""Does the cut (part B2) keep the sentences that people marked as evidence? (CPU, looked at after the result of B2.) Writes out/cut_check.json"""
from common import *
P = load('prompts')['prompts']; r = {'claims with an evidence abstract in the prompt': 0, 'at least one whole evidence group kept': 0, 'no evidence sentence kept': 0}
for q in A:
    d = [x for x in P[q]['three'] if s.evidence[q].get(x)]
    if not d: continue
    r['claims with an evidence abstract in the prompt'] += 1; p = P[q]['cut passages']; z = [[s.sentences[x][i].strip() in p for i in g['sentences']] for x in d for g in s.evidence[q][x]]
    r['at least one whole evidence group kept'] += any(all(g) for g in z); r['no evidence sentence kept'] += not any(any(g) for g in z)
write('cut_check', r); print(r)

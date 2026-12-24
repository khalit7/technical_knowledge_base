"""After the first review: counts from the saved answers, no new run. The needles' ranges with whole texts redrawn (the 200 needles share 10 texts), how far back "the newest that fit" reaches, notes that held the answer, the newer rounds that state no fact. CPU. Writes out/recount.json"""
import common as C, json, re
from datetime import datetime as T
import numpy as np
N = json.load(open(f'{C.OUT}/needles.json')); a, p = C.answers('A_length2'), C.answers('A_place'); g = [n['hay'] for n in N]
f = lambda A, k: np.array([float(n['name'].split()[1].lower() in A[k(n)]['answer'].lower()) for n in N])
L = lambda x: f(a, lambda n: f"{n['id']}|{x}|without"); P = lambda x: f(p, lambda n: f"{n['id']}|{x}|without")
R = {'texts': len(set(g)), 'without: 30000 minus 1000': C.ranges(L(30000) - L(1000), g), 'without: middle minus first': C.ranges(P(.5) - P(0), g), 'without: middle minus last': C.ranges(P(.5) - P(1), g)}
I = json.load(open(f'{C.BIG}/memory_info.json')); D = lambda s: T.strptime(s[:10], '%Y/%m/%d'); X = {x['question_id']: x for x in json.load(open(f'{C.BIG}/raw/longmemeval_s_cleaned.json'))}
w = []
for k, j in C.jobs('M').items():
    q, h = k.split('|')
    if h == 'full newest': d = re.findall(r'--- Conversation of (\S+)', j['prompt']); w.append((len(d), (D(X[q]['question_date']) - D(min(d))).days))
assert len(w) == 136; R['newest that fit, medians'] = {'conversations': float(np.median([x for x, _ in w])), 'days back': float(np.median([y for _, y in w]))}
J = {**json.load(open(f'{C.BIG}/judged_1.json')), **json.load(open(f'{C.BIG}/judged_2.json'))}; ok = {(x['q'], x['answer']): J[str(x['id'])] == 'yes' for n in (1, 2) for x in json.load(open(f'{C.BIG}/judge_items_{n}.json'))}
S, SJ = C.answers('M_notes'), C.jobs('M_notes'); nrm = lambda t: ' ' + re.sub(r'[^a-z0-9]+', ' ', t.lower()).strip() + ' '; bad = [q for q in I if I[q]['type'] != 'knowledge-update' and len(I[q]['answer'].split()) <= 4 and not ok[q, S[f'{q}|full summaries']['answer']]]
R['said once, short reference, wrong from all notes'] = {'of': len(bad), "the reference's words stand in the notes": sum(nrm(I[q]['answer']) in nrm(SJ[f'{q}|full summaries']['prompt'].split('Today is')[0]) for q in bad)}
# read by hand, all 48 pairs (question id: what the newer round says)
both = [q for q in I if I[q]['type'] == 'knowledge-update' and I[q]['now'] and len(set(I[q]['found full'])) == 2]
R['of the 48, the newer round states a plan'] = {'07741c45': 'looking forward to storing the sneakers in a shoe rack', 'c6853660': 'thinking of changing the limit to two cups'}; assert set(R['of the 48, the newer round states a plan']) <= set(both)
R['of the 48, the reference is the earlier value'] = {'618f13b2': 'six times at 17:45, four times at 22:16 of the same day; reference: six'}
A = C.answers('M'); R['of the 48, wrong with dates'] = [q for q in both if not ok[q, A[f'{q}|full pieces']['answer']]]
C.write('recount', R); print(json.dumps(R, indent=1))

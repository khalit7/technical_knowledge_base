"""Section 2 of PLAN.md: counts. CPU. Needs leak.answers.json (judge: Qwen2.5-14B-Instruct). Writes out/leak.json; `python -B leak.py hand` prints 50 judgements to check by hand."""
from common import *
from leak_prompts import *
s, S = sets(); J = json.load(open(BIG + '/leak_pairs.json')); A = answers('leak'); P, T = J['pairs'], J['texts']; yes = lambda k: A[k].lower().strip(' .').startswith('entail'); H = answers('scifact'); ids = S['188']
own = {i: any(yes(k) for r in P[i]['own'] for k in r) for i in ids}; con = {i: any(yes(k) for r in P[i]['control'] for k in r) for i in ids}
strict = {i: any(any(yes(k) for k in r) and not yes(c) for r, c in zip(P[i]['own'], P[i]['claim'])) for i in ids}; scon = {i: any(any(yes(k) for k in r) and not yes(c) for r, c in zip(P[i]['control'], P[i]['claim'])) for i in ids}
def numbers(t): return {x for x in re.findall(r'\d+(?:\.\d+)?', t.replace(',', '')) if len(x.replace('.', '')) >= 2 and not (x.isdigit() and 1900 <= int(x) <= 2030)}
def shared(i, j): return numbers(H['hyde|' + i]) & set().union(*(numbers(s.texts[d]) for d in s.rel[j])) - numbers(s.claims[i])
num = {i: bool(shared(i, i)) for i in ids}; ncon = {i: bool(shared(i, P[i]['other'])) for i in ids}; L = {i: s.label(i) for i in ids}; sub = {'all': ids, 'supported': [i for i in ids if L[i] == 'SUPPORT'], 'contradicted': [i for i in ids if L[i] == 'CONTRADICT']}
c = lambda d: {g: [sum(d[i] for i in v), len(v)] for g, v in sub.items()}
out = {'labels': {l: sum(x.lower().startswith(l) for x in A.values()) for l in ('entail', 'contra', 'neutral')}, 'judgements': len(A), 'sentences per passage': round(np.mean([len(P[i]['sentences']) for i in ids]), 1), 'the published rule': c(own), 'control': c(con), 'stricter: not from the claim alone': c(strict), 'stricter, control': c(scon), 'passages with a number': sum(bool(numbers(H['hyde|' + i])) for i in ids), 'a shared number': c(num), 'a shared number, control': c(ncon)}
raw = json.load(open(BIG + '/scores_raw.json'))['scifact']; out['gain'] = {}
for name, d in (('the published rule', own), ('stricter', strict)):
    for n in ('minilm', 'merged', 'bm25'):
        for v in (True, False):
            q = [i for i in ids if d[i] == v]; a, b = (np.array([raw[n][k][i]['ndcg@10'] for i in q]) for k in ('claim', 'hyde + claim')); out['gain'][f'{name}, {n}, {"matched" if v else "not matched"}'] = {'claims': len(q), 'claim': round(a.mean(), 4), 'hyde + claim': round(b.mean(), 4), 'diff': both(b - a, groups(s, q))}
echo = {i: any(yes(k) for k in P[i]['claim']) for i in ids}; out['some sentence follows from the claim'] = c(echo)  # added after the third review: does wren say the claim again?
if os.path.exists(HERE + '/out/hand.json'): h = read('hand'); out['by hand'] = {'yes, right': [sum(x['hand'] for x in h if x['judge']), sum(x['judge'] for x in h)], 'no, right': [sum(not x['hand'] for x in h if not x['judge']), sum(not x['judge'] for x in h)]}
write('leak', out); print(json.dumps(out, indent=0))
if sys.argv[1:] == ['hand']:
    ks = sorted({k for i in ids for r in P[i]['own'] for k in r}, key=int); r = random.Random(9); Y = r.sample([k for k in ks if yes(k)], 25); N = r.sample([k for k in ks if not yes(k)], 25)
    for k in Y + N: print('\n#', k, 'YES' if yes(k) else 'no', '\n S1', T[k][0], '\n S2', T[k][1])

"""Section 2 of PLAN.md: the pairs for the judge. Writes leak.prompts.jsonl and <BIG>/leak_pairs.json"""
from common import *
NLI = 'Given the premise sentence S1, determine if the hypothesis sentence S2 is entailed or contradicted or neutral, by three labels: entailment, contradiction, neutral.\nRespond only with one of the labels.\nS1: {a}\nS2: {b}\nLabel:'
def rouge2(a, b):
    f = lambda t: (lambda w: {(x, y) for x, y in zip(w, w[1:])})(re.findall(r'[a-z0-9]+', t.lower())); x, y = f(a), f(b); n = len(x & y); return 2 * n / (len(x) + len(y)) if n else 0.
def sentences(t): return [x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"(\[])', ' '.join(t.split())) if len(x.split()) >= 4]
def evidence(s, i): return list(dict.fromkeys(s.sentences[d][j].strip() for d, es in s.evidence[i].items() for e in es for j in e['sentences']))
def others(s, ids):
    """each claim gets the next one of a shuffled order whose marked abstracts are all different"""
    o = list(ids); random.Random(5).shuffle(o); r = {}
    for n, i in enumerate(o): r[i] = next(x for x in o[n + 1:] + o[:n] if not set(s.rel[x]) & set(s.rel[i]))
    return r
if __name__ == '__main__':
    s, S = sets(); H = answers('scifact'); O = others(s, S['188']); rows = {}; pairs = {}
    def add(a, b): k = str(rows.setdefault((a, b), len(rows))); return k
    for i in S['188']:
        sn = [x for x in sentences(H['hyde|' + i]) if rouge2(x, s.claims[i]) < .95]
        pairs[i] = {'sentences': sn, 'evidence': evidence(s, i), 'other': O[i], 'own': [[add(e, x) for e in evidence(s, i)] for x in sn], 'control': [[add(e, x) for e in evidence(s, O[i])] for x in sn], 'claim': [add(s.claims[i], x) for x in sn], 'claim itself': [add(e, s.claims[i]) for e in evidence(s, i)]}
    prompts('leak', [dict(key=str(n), prompt=NLI.format(a=a, b=b), max=4) for (a, b), n in rows.items()]); json.dump({'pairs': pairs, 'texts': {str(n): k for k, n in rows.items()}}, open(BIG + '/leak_pairs.json', 'w'), ensure_ascii=False)

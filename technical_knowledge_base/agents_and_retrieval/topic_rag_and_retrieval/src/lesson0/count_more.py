"""Counts for the round of 2026-12-23: the training claims (PLAN_training_claims.md), the 188 split by the experts' verdict, the prompt without its instruction, and the 188 by whether an abstract WITH EVIDENCE was in the prompt.
CPU only, needs the answers in $RAGW/gen. Writes out/more.json.  python -B count_more.py"""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import numpy as np, ragw as W
from collections import Counter
from training_claims import sets
s, allv, main, why = sets(); G = json.load(open(W.path('gen', 'wren.json')))['answers']; T = json.load(open(W.path('gen', 'wren_train.json')))['answers']; N = json.load(open(W.path('gen', 'wren_no_instruction.json')))
HOW = ('memory', 'bm25', 'memory, forced', 'bm25, forced'); L = s.label
def linked(ids):
    """A group number for each claim: claims that share a marked abstract, directly or through another claim, are one group."""
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in ids:
        for d in s.rel[q]: up[top(('d', d))] = top(('q', q))
    names = {}; return np.array([names.setdefault(top(('q', q)), len(names)) for q in ids])
def draws(g, n=10000, seed=0):
    """n x claims: how often each claim is drawn, when whole groups are drawn."""
    k = g.max() + 1; r = np.random.default_rng(seed); return np.stack([np.bincount(r.integers(0, k, k), minlength=k)[g] for _ in range(n)]).astype(float)
def analyse(ids, ans):
    V = {q: {h: W.verdict(ans[q][h]['answer']) for h in HOW} for q in ids}; R = {h: np.array([V[q][h] == L(q) for q in ids], float) for h in HOW}; sup = np.array([L(q) == 'SUPPORT' for q in ids]); g = linked(ids); n = len(ids); D = {'groups': draws(g), 'claims': draws(np.arange(n))}
    o = {'claims': n, 'supported': int(sup.sum()), 'contradicted': int((~sup).sum()), 'groups of linked claims': int(g.max() + 1), 'always "Supported"': int(sup.sum()), 'a marked abstract among the three': sum(bool(set(ans[q]['bm25']['ids']) & set(s.rel[q])) for q in ids), 'by how': {}, 'passages against memory': {}}
    for h in HOW: o['by how'][h] = {'right': int(R[h].sum()), 'supported, right': int(R[h][sup].sum()), 'contradicted, right': int(R[h][~sup].sum()), 'unable': sum(V[q][h] == 'NEI' for q in ids), 'neither word': sum(V[q][h] == 'OTHER' for q in ids), 'says Supported': sum(V[q][h] == 'SUPPORT' for q in ids)}
    for name, a, b in (('may abstain', 'memory', 'bm25'), ('must choose', 'memory, forced', 'bm25, forced')):
        d = R[b] - R[a]; r = {'fixed': int((d > 0).sum()), 'broken': int((d < 0).sum())}
        for part, m in (('all', np.ones(n, bool)), ('supported', sup), ('contradicted', ~sup)):
            e = {'claims gained': int(d[m].sum()), 'fixed': int((d[m] > 0).sum()), 'broken': int((d[m] < 0).sum()), 'points': round(100 * d[m].mean(), 1)}
            for k, w in D.items(): x = (w[:, m] @ d[m]) / w[:, m].sum(1); e[f'95% interval in points, drawing {k}'] = [round(100 * float(v), 1) for v in np.percentile(x, [2.5, 97.5])]
            r[part] = e
        bal = lambda w: 50 * ((w[:, sup] @ d[sup]) / w[:, sup].sum(1) + (w[:, ~sup] @ d[~sup]) / w[:, ~sup].sum(1))
        r['mean of the two shares, points'] = round(float(bal(np.ones((1, n)))[0]), 1)
        for k, w in D.items(): r[f'mean of the two shares, 95% interval, drawing {k}'] = [round(float(v), 1) for v in np.percentile(bal(w), [2.5, 97.5])]
        o['passages against memory'][name] = r
    return o
out = {'why claims were left out of the main set': why, 'training claims, main set': analyse(main, T), 'training claims, all with a verdict': analyse(allv, T), 'the 188 test claims (looked at after the fact)': analyse(s.answerable, G)}
A = s.answerable; B = [q for q in s.test if q not in set(A)]; an = lambda q: W.verdict(N['answers']['bm25, no instruction'][q]['answer'])
out['abstains'] = {h: {'of the 188': sum(f(q) == 'NEI' for q in A), 'of the 112': sum(f(q) == 'NEI' for q in B), 'right of 188': sum(f(q) == L(q) for q in A)} for h, f in (('from memory', lambda q: W.verdict(G[q]['memory']['answer'])), ('three passages, no instruction', an), ('three passages and the instruction', lambda q: W.verdict(G[q]['bm25']['answer'])))}
ev = {}
for name, there in (('evidence in the prompt', True), ('no evidence in the prompt', False)):
    g = [q for q in A if bool(set(G[q]['bm25']['ids']) & set(s.evidence[q])) == there]; v = {q: W.verdict(G[q]['bm25']['answer']) for q in g}
    ev[name] = {'claims': len(g), 'right': sum(v[q] == L(q) for q in g), 'unable': sum(v[q] == 'NEI' for q in g), 'wrong verdict': sum(v[q] not in ('NEI', L(q)) for q in g), 'from memory, right on the same claims': sum(W.verdict(G[q]['memory']['answer']) == L(q) for q in g)}
out['the 188 by evidence'] = ev
hurt = [q for q in A if W.verdict(G[q]['memory']['answer']) == L(q) != W.verdict(G[q]['bm25']['answer'])]
out['the 21 broken'] = dict(Counter(('evidence in the prompt' if set(G[q]['bm25']['ids']) & set(s.evidence[q]) else 'no evidence in the prompt') + ', ' + ('unable' if W.verdict(G[q]['bm25']['answer']) == 'NEI' else 'wrong verdict') for q in hurt))
json.dump(out, open('out/more.json', 'w'), indent=1); print(json.dumps(out, indent=1))
# asked after the results were in: does wren's memory, made to choose, beat always "Supported"? And the 188 by whether a MARKED abstract was found, with wren's memory on the same claims
def against_constant(ids, ans, h):
    d = np.array([float(W.verdict(ans[q][h]['answer']) == L(q)) - (L(q) == 'SUPPORT') for q in ids]); w = draws(linked(ids)); x = w @ d / w.sum(1); return {'claims': int(d.sum()), 'points': round(100 * d.mean(), 1), '95% interval in points, drawing groups': [round(100 * float(v), 1) for v in np.percentile(x, [2.5, 97.5])]}
out['must choose, against always "Supported" (asked afterwards)'] = {f'{n}, {h}': against_constant(i, a, h + ', forced') for n, i, a in (('main set', main, T), ('the 188', A, G)) for h in ('memory', 'bm25')}
mk = lambda q: bool(set(G[q]['bm25']['ids']) & set(s.rel[q])); ok = lambda q, h: W.verdict(G[q][h]['answer']) == L(q)
out['the 188 by a marked abstract'] = {n: {'claims': len(g), **{h: sum(ok(q, h) for q in g) for h in ('memory', 'bm25')}} for n, g in (('found', [q for q in A if mk(q)]), ('missed', [q for q in A if not mk(q)]))}
out['the 21 broken, by a marked abstract'] = dict(Counter(('found' if mk(q) else 'missed') + ', ' + ('unable' if W.verdict(G[q]['bm25']['answer']) == 'NEI' else 'wrong verdict') for q in hurt))
json.dump(out, open('out/more.json', 'w'), indent=1); print(json.dumps({k: out[k] for k in list(out)[-3:]}, indent=1))
# round 2: right verdicts without the strict sentence against with it; how often "Contradicted" is said, and is right, when wren must choose; the edited handbook turns every claim round
import invented as I
def pair(a, b, ids): d = np.array(b, float) - np.array(a, float); x = draws(linked(ids)); y = x @ d / x.sum(1); return {'gain': int(d.sum()), '95% interval in claims, drawing groups': [round(len(ids) * float(v), 1) for v in np.percentile(y, [2.5, 97.5])]}
out['the 188, right verdicts, with the strict sentence to without it'] = pair([W.verdict(G[q]['bm25']['answer']) == L(q) for q in A], [an(q) == L(q) for q in A], A)
said = {}
for n, i, a in (('main set', main, T), ('all 505', allv, T), ('the 188', A, G)):
    for h in ('memory, forced', 'bm25, forced'):
        c = [q for q in i if W.verdict(a[q][h]['answer']) == 'CONTRADICT']; said[n + ', ' + h] = {'said Contradicted': len(c), 'and right': sum(L(q) == 'CONTRADICT' for q in c)}
out['must choose: how often "Contradicted", and right'] = said
out['claims whose right answer turns round with the edited handbook'] = sum(I.label(c, 0) != I.label(c, 1) for c in I.CLAIMS)
json.dump(out, open('out/more.json', 'w'), indent=1); print(json.dumps({k: out[k] for k in list(out)[-3:]}, indent=1))
# round 3: if wren had only called 32 more claims contradicted, drawn at random from those it called supported from memory (main set, must choose)
vm = {q: W.verdict(T[q]['memory, forced']['answer']) for q in main}; vb = {q: W.verdict(T[q]['bm25, forced']['answer']) for q in main}
S0 = [q for q in main if vm[q] == 'SUPPORT']; c0 = sum(L(q) == 'CONTRADICT' for q in S0); m0, m1 = (sum(v == 'CONTRADICT' for v in x.values()) for x in (vm, vb)); r0 = sum(vm[q] == 'CONTRADICT' == L(q) for q in main)
out['32 more at random'] = {'called supported from memory': len(S0), 'of these contradicted': c0, 'more': m1 - m0, 'right among them, expected': round((m1 - m0) * c0 / len(S0), 1), 'right in all, percent': round(100 * (r0 + (m1 - m0) * c0 / len(S0)) / m1, 1)}
json.dump(out, open('out/more.json', 'w'), indent=1); print(out['32 more at random'], out['abstains'])

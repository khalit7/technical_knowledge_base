"""wren's answers for the plan's questions 1 to 9. GPU, under gpu1: python 2_answers.py <part> [minutes]. Parts: form, depth, rule, order, cites, used, small. Answers in ~/kb_data/rag/l13/<part>.json; start again to go on."""
import json, sys, time
import common as C, ragw as W
W_ = json.load(open(f'{C.H}/chosen.json'))['wording']; s, M = C.s, C.merged(); P = C.passages; ALL = s.test + C.EV2 + C.NO2
new = lambda q, ids, **k: C.new(s.claims[q], P(ids), wording=W_, **k)
CITE = ('Check a scientific claim against the numbered passages. Use only the passages.\n\nPassages:\n{b}\n\nClaim: {c}\n\nWrite two or three sentences that say what the passages show about the claim. After each sentence put the numbers of the passages it rests on, '
        'like this: [1] or [1][3].\nThen write on a new line "Verdict: " and Supported, Contradicted or Unable to answer.')
def order(q, k, where):
    g = next((d for d in M[q] if d in C.gold(q) and d in s.evidence[q]), C.gold(q)[0]); rest = [d for d in M[q] if d not in s.rel[q]][:k - 1]; i = {'first': 0, 'middle': (k - 1) // 2, 'last': k - 1}[where]; return rest[:i] + [g] + rest[i:]
def jobs(part):
    if part == 'form': return [(f'{q}|{a}', f, {'ids': i}) for q in ALL for i in [M[q][:3]] for a, f in (('old', C.old(s.claims[q], P(i))), ('new', new(q, i)), ('verdict first', new(q, i, first=True)))]
    if part == 'depth': return [(f'{q}|{k}', new(q, M[q][:k]), {'ids': M[q][:k]}) for k, qs in ((1, s.test), (5, s.test), (10, ALL)) for q in qs]
    if part == 'rule': return [(f'{q}|{r}', new(q, M[q][:3], rule=r), {'ids': M[q][:3]}) for q in s.test for r in ('must', 'strict')]
    if part == 'order': return [(f'{q}|{k}|{w}', new(q, order(q, k, w)), {'ids': order(q, k, w)}) for k in (3, 5, 10) for q in C.A for w in ('first', 'middle', 'last')]
    if part == 'cites': return [(q, CITE.format(b=C.block(P(M[q][:3])), c=s.claims[q]), {'ids': M[q][:3]}) for q in C.A]
    if part == 'used':
        F = json.load(open(f'{C.BIG}/form.json')); out = []
        for q in C.A:
            r = C.read(F[f'{q}|new']['answer'])
            if r['verdict'] in ('SUPPORT', 'CONTRADICT') and r['cite'] and 1 <= r['cite'][0] <= 3: i = [d for j, d in enumerate(M[q][:3], 1) if j != r['cite'][0]]; out.append((q, new(q, i), {'ids': i, 'taken away': M[q][r['cite'][0] - 1]}))
        return out
    if part == 'small': import small; return small.jobs()
def long(m):
    """Answers that were cut before the verdict line, asked again with room for 700 tokens; the old text is kept under 'cut'."""
    import os, re
    for part in ('form', 'depth', 'rule', 'order', 'used', 'cites'):
        p = f'{C.BIG}/{part}.json'; G = json.load(open(p)); cut = [k for k, v in G.items() if not k.endswith('|old') and not re.search(r'verdict\W*\s*[a-z]', v['answer'], re.I)]; cut += [k for k, v in G.items() if k.endswith('verdict first') and not re.search(r'comparison:\s*\w', v['answer'], re.I) and C.read(v['answer'])['quote'] and k not in cut]
        J = {j[0]: j for j in jobs(part)}; tmp = f'{C.BIG}/again_{part}.json'; m.run(f'again_{part}', [J[k] for k in cut], new_tokens=700, per=8); N = json.load(open(tmp)) if os.path.exists(tmp) else {}
        for k in cut: G[k] = {**G[k], 'cut': G[k].get('cut', G[k]['answer']), 'answer': N[k]['answer']}
        json.dump(G, open(p, 'w'), ensure_ascii=False); print(part, 'asked again', len(cut), 'still without a verdict', sum(C.read(G[k]['answer'])['verdict'] == 'OTHER' for k in cut))
if __name__ == '__main__':
    if sys.argv[1] == 'long':
        from model import Model
        long(Model()); sys.exit()
    J = {p: jobs(p) for p in sys.argv[1].split(',') if p != 'used'}
    from model import Model
    m = Model(); stop = time.time() + 60 * float(sys.argv[2] if len(sys.argv) > 2 else 22)
    for p in sys.argv[1].split(','):
        if not m.run(p, J.get(p) or jobs(p), stop=stop): print('stopped for time in', p); break

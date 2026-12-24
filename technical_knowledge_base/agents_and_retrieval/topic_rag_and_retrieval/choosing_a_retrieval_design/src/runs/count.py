"""PLAN.md's counts. CPU only; reads ~/kb_data/rag/l21 (this run) and the lessons' saved answers. Writes out.json."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/the_grounded_answer/src/runs', f'{T}/src/world', f'{T}/src/lesson0']
import common as C, ragw as W
s, L = C.s, C.s.label; O = os.path.abspath(W.path('..', 'l21')); load = lambda *p: json.load(open(W.path(*p)))
ST, EN, LI, M = [json.load(open(f'{O}/{n}.json')) for n in ('start', 'end', 'lists')] + [C.merged()]
S = lambda qs, l: [q for q in qs if L(q) == l]
SETS = {'300': s.test, '188': C.A, 'supported': S(C.A, 'SUPPORT'), 'contradicted': S(C.A, 'CONTRADICT'), 'without evidence': C.NO, 'second, all': C.EV2 + C.NO2, 'second, with evidence': C.EV2, 'second, supported': S(C.EV2, 'SUPPORT'), 'second, contradicted': S(C.EV2, 'CONTRADICT'), 'second, without evidence': C.NO2}
V = {'start': {q: W.verdict(x['answer']) for q, x in ST.items()}, 'end': {q: C.read(x['answer'])['verdict'] for q, x in EN.items()}}
G = load('gen', 'wren.json')['answers']; F = load('..', 'l13', 'form.json'); R8 = load('..', 'l8', 'wren_merged.json')
V |= {'memory, old prompt': {q: W.verdict(G[q]['memory']['answer']) for q in s.test}, 'bm25, old prompt (saved)': {q: W.verdict(G[q]['bm25']['answer']) for q in s.test}, 'merged, old prompt': {q: W.verdict(F[f'{q}|old']['answer']) for q in s.test}, 'merged, four lines': {q: C.read(F[f'{q}|new']['answer'])['verdict'] for q in s.test}}
V['merged, old prompt (lesson 7)'] = {q: W.verdict(G[q]['rrf-minilm']['answer']) for q in s.test}
r8 = {q: R8['answers'].get('|'.join([q, *R8['three'][q]['10']]), R8['as it was'][q]) for q in s.test}; V['reranked, old prompt'] = {q: W.verdict(x['answer'] if isinstance(x, dict) else x) for q, x in r8.items()}
WF, WR, L2, C48 = [json.load(open(f'{O}/{n}.json')) for n in ('words_form', 'words_rr_form', 'lists2', 'claim48')]
V['words, four lines'], V['words + reranker, four lines'] = [{q: C.read(x['answer'])['verdict'] for q, x in d.items()} for d in (WF, WR)]
Y = load('..', 'l8', 'wren_why.json'); assert all(Y['four'][q]['RR'] == L2[q][:3] for q in s.test)
RO = load('..', 'l2', 'wren_reordered.json')['answers']; assert all(RO[q]['reordered']['ids'] == L2[q][:3] for q in s.test); V['words + reranker, old prompt'] = {q: W.verdict(RO[q]['reordered']['answer']) for q in s.test}
ok = {a: {q: v == L(q) for q, v in d.items()} for a, d in V.items()}; _b = W.BM25(s.texts); BL = {q: [d for d, _ in _b.search(s.claims[q], 10)] for q in C.A}; o = {'sizes': {k: len(v) for k, v in SETS.items()}}
o['right'] = {a: {n: sum(ok[a][q] for q in c) for n, c in SETS.items() if all(q in ok[a] for q in c)} for a in ok}
o['unable'] = {a: {n: sum(V[a][q] == 'NEI' for q in c) for n, c in SETS.items() if all(q in V[a] for q in c)} for a in ok}
o['no verdict'] = {a: sum(v == 'OTHER' for v in d.values()) for a, d in V.items()}
o['end minus start'] = {n: C.ranges(c, ok['start'], ok['end']) for n, c in SETS.items()}
o['start against the saved run: verdicts that differ, of 300'] = sum(V['start'][q] != V['bm25, old prompt (saved)'][q] for q in s.test)
o['tokens read, mean of 300'] = {a: round(sum(d[q]['read'] for q in s.test) / 300) for a, d in (('start', ST), ('end', EN))}; o['tokens written, mean of 300'] = {a: round(sum(d[q]['written'] for q in s.test) / 300) for a, d in (('start', ST), ('end', EN))}
PAIRS = [('memory, old prompt', 'bm25, old prompt (saved)'), ('bm25, old prompt (saved)', 'merged, old prompt (lesson 7)'), ('merged, old prompt (lesson 7)', 'reranked, old prompt'), ('merged, old prompt', 'merged, four lines'), ('start', 'end'),
         ('start', 'words, four lines'), ('words, four lines', 'end'), ('words + reranker, four lines', 'end'), ('words, four lines', 'words + reranker, four lines'), ('start', 'words + reranker, four lines'), ('start', 'words + reranker, old prompt'), ('words + reranker, old prompt', 'end'), ('words + reranker, old prompt', 'words + reranker, four lines'), ('words + reranker, old prompt', 'reranked, old prompt'), ('words, four lines', 'merged, four lines')]
o['pairs'] = {f'{a} -> {b}': {n: C.ranges(SETS[n], ok[a], ok[b]) for n in SETS if all(q in ok[a] and q in ok[b] for q in SETS[n])} for a, b in PAIRS}
inp = lambda ids, q: bool(set(ids) & set(s.evidence[q])); ptext = lambda d: C.norm(s.docs[d]['title'] + ' ' + s.docs[d]['text'])
def step(q, EN=EN, first=M, ten=LI['end'], k=10):
    x = C.read(EN[q]['answer']); ids = EN[q]['ids']
    if not inp(first[q][:100], q): return 'not in the first 100'
    if not inp(ten[q][:k], q): return 'in the 100, not in the 10 that are reranked'
    if not inp(ids, q): return 'in the 10, not in the first three'
    if x['verdict'] in ('NEI', 'OTHER'): return 'in the prompt, Unable or no verdict'
    if x['verdict'] != L(q): return 'in the prompt, wrong verdict'
    n = x['cite'][0] if x['cite'] else 0; t = C.norm(x['quote'])
    return 'right, exact quote from an abstract with evidence' if 1 <= n <= len(ids) and t and t in ptext(ids[n - 1]) and ids[n - 1] in s.evidence[q] else 'right, quote not exact or not from an abstract with evidence'
g = {}
for q in C.A: g.setdefault(step(q), []).append(q)
o['steps'] = {k: len(v) for k, v in g.items()}; o['steps, claims'] = g; o['right without evidence in the prompt'] = [q for q in C.A if ok['end'][q] and not inp(EN[q]['ids'], q)]
o['evidence in the prompt, of 188'] = {n: sum(inp(d[q]['ids'], q) for q in C.A) for n, d in (('start', ST), ('end', EN), ('words, four lines', WF), ('words + reranker, four lines', WR))}; o['evidence in the first 100 by words, of 188'] = sum(inp(L2[q], q) for q in C.A)
o['steps of the other two, of 188'] = {}
for n, d, lst in (('words, four lines', WF, L2), ('words + reranker, four lines', WR, L2)):
    c = {}
    for q in C.A: z = step(q, d, lst, lst, 100); c[z] = c.get(z, 0) + 1
    o['steps of the other two, of 188'][n] = c
EP = lambda n, qs: C.ranges(qs, {q: inp({'start': ST, 'end': EN, 'wr': WR}[n[0]][q]['ids'], q) for q in qs}, {q: inp({'start': ST, 'end': EN, 'wr': WR}[n[1]][q]['ids'], q) for q in qs})
o['evidence among the three, paired, 188'] = {'words -> last set-up': EP(('start', 'end'), C.A), 'words -> words + reranker': EP(('start', 'wr'), C.A), 'words + reranker -> last set-up': EP(('wr', 'end'), C.A)}
m3 = {q: M[q][:3] for q in C.A}; hit = lambda f: {q: inp(f(q), q) for q in C.A}; o['evidence among the three, paired, 188'] |= {'words -> merged': C.ranges(C.A, hit(lambda q: ST[q]['ids']), hit(lambda q: m3[q])), 'merged -> last set-up': C.ranges(C.A, hit(lambda q: m3[q]), hit(lambda q: EN[q]['ids']))}; o['evidence among the three, paired, the 211 others'] = {'words -> words + reranker': EP(('start', 'wr'), C.EV2)}; o['evidence in the prompt, of the 211 others'] = {n: sum(inp(d[q]['ids'], q) for q in C.EV2) for n, d in (('words, four lines', WF), ('words + reranker, four lines', WR))}; o['evidence among the merged first three'] = sum(hit(lambda q: m3[q]).values())
o['evidence in the first ten, of 188'] = {'words': sum(inp(BL[q][:10], q) for q in C.A), 'merged': sum(inp(M[q][:10], q) for q in C.A)}
_d, _X = W.vectors('scifact', 'minilm', 'docs'); _i, _Q = W.vectors('scifact', 'minilm', 'claims'); _at = {q: i for i, q in enumerate(_i)}; ME = dict(zip(C.A, W.search(_Q[[_at[q] for q in C.A]], _X, _d, 3)))
o['evidence in the first three by meaning and not by words, of 188'] = sum(inp([d for d, _ in ME[q]], q) and not inp(BL[q][:3], q) for q in C.A)
o['claim 48'] = {n: x['answer'] for n, x in C48.items()} | {'words, four lines (the study first of three)': WF['48']['answer'], 'last set-up': EN['48']['answer'], 'start, old prompt': ST['48']['answer']}
o['wrong way round'] = {a: {n: sum(V[a][q] in ('SUPPORT', 'CONTRADICT') and not ok[a][q] for q in SETS[n]) for n in SETS} for a in ('start', 'end', 'words, four lines', 'words + reranker, four lines')}
json.dump(o, open(f'{H}/out.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps({k: {n: [e['diff'], *e['linked']] for n, e in v.items()} for k, v in o['pairs'].items()}, indent=0)); [print(k, o[k]) for k in ('right', 'unable', 'no verdict', 'steps', 'evidence in the prompt, of 188', 'evidence among the three, paired, 188', 'steps of the other two, of 188', 'evidence in the first ten, of 188')]

"""The word search over the code, with names such as shard_experts cut at "_" as before, and with the whole name kept as one more word: is the right file among the first 5 pieces? BM25 alone and merged with MiniLM; for wren's first query to the index tool, and for the question itself. Also how often a first grep pattern matched no line, of wren's 64 and Claude Opus's 64 by description, and three counts on wren's short queries. A check made after the results. Every gain with its range. Writes out/whole_names.json. CPU, 4 threads."""
import os, re, json, statistics as st, numpy as np; os.environ['L14_LIBRARY'] = 'code'
from library import *; from l14_results import load, Q as HQ, typ
G = lambda n: json.load(open(f'{BIG}/gen/{n}.json')); K = {q['id']: q for q in json.load(open(BIG + '/code_questions.json'))}; o = {}
keep = lambda t: W.words(t) + [w.lower() for w in re.findall(r'\w*_\w+', t)]
lib = Library('code'); bms = {'cut': lib.bm, 'kept whole too': W.BM25({i: whole(d) for i, d in lib.docs.items()}, words=keep)}
F = {x['id']: x['found'][0]['query'] for x in G('7b.code.search')}
for kind, z in (('by name', 'n'), ('by description', 'w')):
    ids = [i for i in K if i.endswith(z)]
    for what, text in (("wren's first query", F), ('the question itself', {i: K[i]['question'] for i in ids})):
        h = {}
        for n, bm in bms.items():
            lib.bm = bm; hit = lambda l, i: K[i]['file'] in [d.rsplit(':', 1)[0] for d in l[:5]]
            h[n] = {'BM25': [int(hit(lib.words(text[i]), i)) for i in ids], 'merged': [int(hit(lib.find(text[i], 5), i)) for i in ids]}; o[f'{kind}, {what}, names {n}'] = {'n': len(ids), **{s: sum(v) for s, v in h[n].items()}}
        for s in ('BM25', 'merged'):  # whole names against cut names: won, lost, and the difference of a hundred with its range (questions drawn 20,000 times)
            d = np.array(h['kept whole too'][s]) - np.array(h['cut'][s]); m = d[np.random.default_rng(1).integers(0, len(d), (20000, len(d)))].mean(1); o[f'{kind}, {what}, gain of {s}'] = {'won': int((d > 0).sum()), 'lost': int((d < 0).sum()), 'of a hundred': [round(100 * float(x), 1) for x in (d.mean(), *np.quantile(m, [.025, .975]))]}
wg = [x for x in G('7b.code.grep') if x['id'].endswith('w')]; og = G('opus.code.grep'); none = lambda t: 'No matching line' in t
o['first pattern matched no line'] = {'n': len(wg), 'wren': sum(none(next(m['content'] for m in x['messages'] if m['role'] == 'tool')) for x in wg), 'claude': sum(bool(x['found']) and none(x['texts'][0]) for x in og), 'claude, no pattern at all': sum(not x['found'] for x in og)}
q = {x['id']: x for x in HQ}; A = {a: {x['id']: x for x in load('7b', 'count', a) if typ[x['id']] == 'bridge'} for a in ('loop', 'one3')}; once = [i for i, x in A['loop'].items() if len(x['found']) == 1]
hs = lambda t: set(W.words(t)); T = {r['id']: whole(r) for r in W.jsonl(BIG + '/hotpot_library.jsonl')}; only = [i for i in once if A['one3'][i]['both'] and not A['loop'][i]['both']]
drop = [(hs(q[i]['question']) - hs(A['loop'][i]['found'][0]['query'])) & hs(' '.join(T[g] for g in q[i]['gold'] if g not in A['loop'][i]['found'][0]['ids'])) for i in only]
o['searched once'] = {'n': len(once), 'median words, query': st.median(len(A['loop'][i]['found'][0]['query'].split()) for i in once), 'median words, question': st.median(len(q[i]['question'].split()) for i in once), 'only the question brought both': len(only), 'only its query brought both': sum(A['loop'][i]['both'] and not A['one3'][i]['both'] for i in once), 'a dropped word stands in the missed paragraph': sum(bool(d) for d in drop)}
C = {x['id']: x for x in load('7b', 'count', 'loop-C') if typ[x['id']] == 'comparison'}; o['told to plan, comparison'] = {'both came': sum(x['both'] for x in C.values()), 'of these wrong': sum(x['both'] and not x['right'] for x in C.values())}
json.dump(o, open(HERE + '/out/whole_names.json', 'w'), indent=1); print(json.dumps(o, indent=1))

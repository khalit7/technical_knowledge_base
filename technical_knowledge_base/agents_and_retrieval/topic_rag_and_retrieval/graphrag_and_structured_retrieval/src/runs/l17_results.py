"""All numbers of the lesson from the saved runs: out/results.json. Redraws of questions, 10,000, 95%; claims that cite the same abstract are drawn as one group. Parts whose runs are missing are left out and named."""
import json, os, re, statistics as st, sys, types, numpy as np
import graph as G; from graph import W, BIG
L14 = os.path.expanduser('~/kb_data/rag/l14'); src = open(G.T + '/agentic_retrieval/src/runs/l14_results.py').read()
ns = {'__file__': G.T + '/agentic_retrieval/src/runs/l14_results.py', '__name__': 'l14'}; sys.path.insert(0, G.T + '/agentic_retrieval/src/runs'); exec(compile(src, 'l14_results.py', 'exec'), ns); rng, groups, _l = ns['rng'], ns['groups'], ns['_l']; LINK = ns['LINK']     # LINK: lesson 14's groups of questions that share a paragraph
J = lambda f: json.load(open(f)) if os.path.exists(f) else None; out = {}; missing = []
def side(who, a, b):
    r = J(f'{BIG}/gen/judge.{who}.{a}.{b}.json')
    if not r: missing.append(f'judge {who} {a} {b}'); return None
    o = {}; v = {'a': 1, 'tie': .5, 'b': 0}
    for c in ('coverage', 'directness'):
        f, s = [v[x['ab'][c]] for x in r], [1 - v[x['ba'][c]] for x in r]; m = [(x + y) / 2 for x, y in zip(f, s)]
        o[c] = {'n': len(r), 'wins shown first': [sum(x == 1 for x in f), sum(x == .5 for x in f)], 'wins shown second': [sum(x == 1 for x in s), sum(x == .5 for x in s)], 'win rate first': round(100 * st.mean(f), 1), 'win rate second': round(100 * st.mean(s), 1), 'first minus second': rng([x - y for x, y in zip(f, s)]), 'win rate, both orders': rng(m), 'same winner in both orders': sum(x == y != .5 for x, y in zip(f, s))}
    return o
out['judge'] = {f'{w} {a} {b}': s for w in ('claude', 'wren') for a, b in (('graph', 'search'), ('graph', 'clusters')) if (s := side(w, a, b))}
out['squares'] = {w: [''.join({'a': 'g', 'b': 's', 'tie': 't'}[x['ab']['coverage']] for x in r), ''.join({'a': 's', 'b': 'g', 'tie': 't'}[x['ba']['coverage']] for x in r)] for w in ('claude', 'wren') if (r := J(f'{BIG}/gen/judge.{w}.graph.search.json'))}   # graph shown first, then second: whose answer covers more, for each question
if (r := J(f'{BIG}/gen/judge.same.graph.graph.json')): out['judge']['two equal answers'] = {c: {k: sum(x['ab'][c] == k for x in r) for k in ('a', 'b', 'tie')} for c in ('coverage', 'directness')}
out['lengths'] = {a: round(st.mean(len(x['answer'].split()) for x in r), 1) for a in ('graph', 'clusters', 'search') if (r := J(f'{BIG}/gen/whole.{a}.json'))}
def longer(b):     # of Claude's verdicts on "covers more" with a winner and unequal lengths, how often the longer answer won
    r, L = J(f'{BIG}/gen/judge.claude.graph.{b}.json'), {a: [len(x['answer'].split()) for x in J(f'{BIG}/gen/whole.{a}.json')] for a in ('graph', b)}; o = []
    for x, g, h in zip(r, L['graph'], L[b]):
        for k, me in (('ab', 'a'), ('ba', 'b')):
            v = x[k]['coverage']
            if v != 'tie' and g != h: o.append((v == me) == (g > h))
    return [sum(o), len(o), round(100 * st.mean(o))]
out['longer answer won'] = {b: longer(b) for b in ('search', 'clusters')}
out['whole'] = {a: {k: round(st.mean(x[k] for x in r), 1) for k in ('points', 'above 0', 'at 80 or more', 'used', 'reports used')} for a in ('graph', 'clusters') if (r := J(f'{BIG}/gen/whole.{a}.json'))}
if (r := J(f'{BIG}/gen/whole.search.json')): out['whole']['search'] = {'abstracts': round(st.mean(len(x['ids']) for x in r), 1)}
if (c := J(f'{BIG}/gen/claims.json')):
    s = W.scifact(); g = groups(s); o = {}
    for n, sub in (('188', c), ('supported', [x for x in c if x['label'] == 'SUPPORT']), ('contradicted', [x for x in c if x['label'] == 'CONTRADICT'])): ok = {k: [x[k]['verdict'] == x['label'] for x in sub] for k in ('graph', 'search')}; o[n] = {'n': len(sub), 'right': {k: sum(v) for k, v in ok.items()}, 'unable': {k: sum(x[k]['verdict'] == 'NEI' for x in sub) for k in ok}, 'graph minus search': rng([int(a) - int(b) for a, b in zip(ok['graph'], ok['search'])], [g[x['id']] for x in sub])}
    out['claims'] = o
else: missing.append('claims')
V = (J('out/walk_choice.json') or {}).get('variant'); Q = {q['id']: q for q in J(L14 + '/hotpot_questions.json')['count'] if q['type'] == 'bridge'}
def arm(f):
    r = J(f)
    if not r: missing.append(os.path.basename(f)); return None
    return {x['id']: x | {'loose': _l['judge'](_l['loose'](x['messages']), Q[x['id']]['answer'])['right']} for x in r if x['id'] in Q}
A = {a: arm(f'{L14}/gen/7b.count.{a}.json') for a in ('one3', 'one6', 'one15', 'loop-C', 'same-C')} | {a: arm(f'{BIG}/gen/read.count.{V}.{a}.json') for a in ('g3', 'g6', 'g15', 'gsame', 'gloop')}; A = {a: v for a, v in A.items() if v}
if any(a[0] == 'g' for a in A):
    d = lambda a, b, k: rng([int(A[a][i][k]) - int(A[b][i][k]) for i in Q], [LINK[i] for i in Q]); o = {'arms': {a: {'both': sum(x['both'] for x in v.values()), 'right': sum(x['loose'] for x in v.values()), 'strict': sum(x['right'] for x in v.values()), 'searches': round(st.mean(len(x['found']) for x in v.values()), 2), 'read': round(st.mean(sum(c['read'] for c in x['calls']) for x in v.values())), 'written': round(st.mean(sum(c['written'] for c in x['calls']) for x in v.values())), 'different passages': round(st.mean(len({i for f in x['found'] for i in f['ids']}) for x in v.values()), 1), 'passages': round(st.mean(sum(len(f['ids']) for f in x['found']) for x in v.values()), 1)} for a, v in A.items()}, 'paired': {}}
    for a, b in (('gsame', 'same-C'), ('loop-C', 'gsame'), ('gloop', 'loop-C'), ('loop-C', 'same-C'), ('g3', 'one3'), ('g6', 'one6'), ('g15', 'one15'), ('gloop', 'gsame'), ('g15', 'loop-C'), ('one15', 'loop-C')):
        if a in A and b in A: o['paired'][f'{a} minus {b}'] = {k: d(a, b, k) for k in ('both', 'loose', 'right')} | {'both, only first, only second': [sum(A[a][i]['both'] and not A[b][i]['both'] for i in Q), sum(A[b][i]['both'] and not A[a][i]['both'] for i in Q)]}
    out['walk'] = o
for lib in ('scifact', 'hotpot'):
    r = list(W.jsonl(f'{BIG}/gen/triples.{lib}.jsonl')); t = [x for x in W.jsonl(f'{BIG}/gen/extract_time.jsonl') if x['library'] == lib and x['when'] > '2026-12-24 17:0' and x['texts'] > 100]; a, b = sum(x['texts'] for x in t), sum(x['seconds'] for x in t); out['build ' + lib] = {'texts': len(r), 'relations': sum(map(len, G.load(lib).values())), 'read': sum(x['read'] for x in r), 'written': sum(x['written'] for x in r), 'timed texts': a, 'seconds for them': round(b, 1), 'minutes for all': round(b / a * len(r) / 60, 1)}     # one stretch of the second library was stopped before its time was written down
if 'walk' in out: b = out['build hotpot']; a = out['walk']['arms']; sd = J(f'{BIG}/gen/seeds.json'); nm = sum(sd[i]['read'] + sd[i]['written'] for i in Q) / len(Q); f = lambda k: a[k]['read'] + a[k]['written']; out['walk'] |= {'tokens for the names of a question': round(nm), 'questions until the graph has saved its own building': round((b['read'] + b['written']) / (f('loop-C') - f('gsame') - nm))}
out['missing'] = missing; json.dump(out, open('out/results.json', 'w'), indent=1); print(json.dumps(out, indent=1))

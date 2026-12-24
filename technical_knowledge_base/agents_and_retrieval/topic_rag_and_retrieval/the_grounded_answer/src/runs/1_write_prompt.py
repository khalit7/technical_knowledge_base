"""The wordings (A to D, then E and F, in which the passage number has a line of its own) on the writing set of 90 training claims, with the old prompt beside them. GPU, under gpu1. Add "count" to count again."""
import json, os, sys
import common as C, ragw as W
s, M = C.s, C.merged(); Q = C.WRITING; jobs = [(f'{q}|old', C.old(s.claims[q], C.passages(M[q][:3])), {}) for q in Q] + [(f'{q}|{w}', C.new(s.claims[q], C.passages(M[q][:3]), wording=w), {}) for w in 'ABCDEF' for q in Q]
if 'count' not in sys.argv:
    from model import Model
    assert Model().run('writing', jobs)
G = json.load(open(f'{C.BIG}/writing.json')); out = {}
for w in ['old', *'ABCDEF']:
    v = {q: W.verdict(G[f'{q}|{w}']['answer']) if w == 'old' else C.read(G[f'{q}|{w}']['answer'])['verdict'] for q in Q}
    out[w] = {'right of 90': sum(v[q] == s.label(q) for q in Q), **{l: sum(v[q] == s.label(q) for q in Q if s.label(q) == l) for l in ('SUPPORT', 'CONTRADICT', 'NEI')}, 'no verdict read': sum(x == 'OTHER' for x in v.values())}
    if w != 'old':
        r = {q: C.read(G[f'{q}|{w}']['answer']) for q in Q}; out[w] |= {'quotes given': sum(bool(x['quote']) for x in r.values()), 'word for word in one of the three': sum(bool(x['quote']) and any(C.norm(x['quote']) in C.norm(' '.join(p)) for p in C.passages(M[q][:3])) for q, x in r.items()), 'verdict given, number given': [sum(x['verdict'] in ('SUPPORT', 'CONTRADICT') for x in r.values()), sum(x['verdict'] in ('SUPPORT', 'CONTRADICT') and bool(x['cite']) for x in r.values())]}; out[w] |= {'word for word in the passage it names': sum(bool(x['quote']) and bool(x['cite']) and 1 <= x['cite'][0] <= 3 and C.norm(x['quote']) in C.norm(' '.join(C.passages(M[q][:3])[x['cite'][0] - 1])) for q, x in r.items())}
json.dump(out, open(f'{C.H}/1_write_prompt.json', 'w'), indent=1); print(json.dumps(out, indent=1))

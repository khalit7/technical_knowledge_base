"""What the scripts of lesson 16's runs share: folders, claims, merged lists, prompts, ranges. CPU only.
Large files: ~/kb_data/rag/l16. Run with ~/kb_data/rag/venv/bin/python -B."""
import json, os, random, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path.insert(0, f'{T}/src/world')
import numpy as np, ragw as W
BIG = os.path.abspath(W.path('..', 'l16')); OUT = f'{H}/../out'; os.makedirs(f'{BIG}/jobs', exist_ok=True); os.makedirs(f'{BIG}/answers', exist_ok=True); os.makedirs(OUT, exist_ok=True)
s = W.scifact(); A = s.answerable; NO = [q for q in s.test if s.label(q) == 'NEI']
from functools import lru_cache
@lru_cache(None)
def tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(W.snapshot(*W.GENERATOR))
def n_tok(x): return len(tok()(x, add_special_tokens=False)['input_ids'])
@lru_cache(None)
def size(d): return n_tok(passage(1, d))
def passage(i, d): return f"passage {i}: {s.docs[d]['title'].rstrip('.')}. {s.docs[d]['text'].strip()}\n\n"
def gold(q): return [d for d in s.rel[q] if d in s.evidence[q]] or list(s.rel[q])
def library(ids): return 'Passages:\n\n' + ''.join(passage(i, d) for i, d in enumerate(ids, 1))
def check(q, ids):
    """The lesson's prompt: the texts first, the claim and the instructions last."""
    return library(ids) + (f'Is the following scientific claim supported or contradicted by the passages above?\nClaim: {s.claims[q]}\n'
        'Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on. Use only the passages above.')
def save(name, jobs):
    """jobs: [{'key', 'prompt', 'new' (tokens), ...}]"""
    assert len({j['key'] for j in jobs}) == len(jobs), name
    p = f'{BIG}/jobs/{name}.jsonl'
    with open(p + '.new', 'w') as f: f.writelines(json.dumps(j, ensure_ascii=False) + '\n' for j in jobs)
    os.replace(p + '.new', p)
    print(name, len(jobs), 'jobs')
def jobs(name): return {j['key']: j for j in map(json.loads, open(f'{BIG}/jobs/{name}.jsonl'))}
def answers(name): return json.load(open(f'{BIG}/answers/{name}.json'))
def linked(C):
    """Claims that share a marked abstract get the same group number."""
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in C:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in C])
def ranges(x, groups, n=10000):
    """Mean of x (one number per question) in points of 100, with a 95% range from redrawing whole groups."""
    x = np.asarray(x, float); g = np.unique(np.asarray(groups), return_inverse=True)[1]; k = g.max() + 1; r = np.random.default_rng(0); m = []
    for _ in range(n): w = np.bincount(r.integers(0, k, k), minlength=k)[g]; m.append((w * x).sum() / w.sum())
    lo, hi = np.percentile(m, [2.5, 97.5]); return {'diff': round(100 * x.mean(), 1), 'low': round(100 * lo, 1), 'high': round(100 * hi, 1), 'up': int((x > 0).sum()), 'down': int((x < 0).sum()), 'of': len(x)}
def write(name, v): json.dump(v, open(f'{OUT}/{name}.json', 'w'), indent=1, ensure_ascii=False); print('wrote out/' + name + '.json')

"""Shared by this lesson's scripts: the world's loader, the sets of claims, wren's searches, ranges. CPU only.
P="nice -n 15 $HOME/kb_data/rag/venv/bin/python -B" with OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1"""
import json, os, re, sys, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOPIC = os.path.abspath(HERE + '/../../..'); sys.path[:0] = [TOPIC + '/src/world', TOPIC + '/src/lesson0']
import ragw as W
BIG = os.path.expanduser('~/kb_data/rag/l12'); os.makedirs(HERE + '/out', exist_ok=True)
def write(name, v): json.dump(v, open(f'{HERE}/out/{name}.json', 'w'), indent=1, ensure_ascii=False); print('wrote', name)
def read(name): return json.load(open(f'{HERE}/out/{name}.json'))
def answers(name): return json.load(open(f'{BIG}/{name}.answers.json'))
def prompts(name, rows):
    """rows: {'key', 'prompt', 'max', and optionally 'n', 'temperature'} -> <BIG>/<name>.prompts.jsonl for generate.py"""
    assert len({r['key'] for r in rows}) == len(rows); open(f'{BIG}/{name}.prompts.jsonl', 'w').writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows); print(name, len(rows), 'prompts')
def sets():
    """the 188 (test claims with a verdict), the 300, 60 training claims for reading prompts, 260 others for a second look; none of the 320 shares a marked abstract with a test claim (lesson 0)."""
    from training_claims import sets as f
    here = os.getcwd(); s, _, main, _ = f(); os.chdir(here); m = sorted(main); random.Random(12).shuffle(m); assert len(m) == 320
    return s, {'188': s.answerable, '300': s.test, 'read': m[:60], '260': m[60:]}
def groups(s, claims):
    """Claims that share a marked abstract, directly or through others, form one group."""
    par = {}
    def f(x):
        par.setdefault(x, x)
        while par[x] != x: x = par[x]
        return x
    for q in claims:
        for d in s.rel[q]: par[f('q' + q)] = f('d' + d)
    return [f('q' + q) for q in claims]
def rng(d, g=None, n=10000, seed=0):
    """mean of the differences d and the middle 95% of 10,000 redraws; with g whole groups are drawn. -> [mean, low, high]"""
    d = np.asarray(d, float); r = np.random.default_rng(seed)
    if g is None: m = np.concatenate([d[r.integers(0, len(d), (1000, len(d)))].mean(1) for _ in range(n // 1000)])
    else:
        k = {}; idx = np.array([k.setdefault(x, len(k)) for x in g]); S = np.bincount(idx, d); C = np.bincount(idx); i = [r.integers(0, len(S), (1000, len(S))) for _ in range(n // 1000)]; m = np.concatenate([S[j].sum(1) / C[j].sum(1) for j in i])
    return [float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]
def both(d, g, scale=1, nd=4): return {k: [round(scale * x, nd) for x in rng(d, v)] for k, v in (('plain', None), ('linked', g))}

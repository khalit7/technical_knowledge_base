"""Where do filter first and filter inside cost the same, in collections of three sizes? And: how many questions have no allowed paragraph among their nearest hundred? Writes out/crossing.json.
Graphs as in run_walks.sh on the first 62,500 and 250,000 paragraphs, random owners, recall 0.95 (ef raised, read between two settings); the million from out/walks.jsonl. After a script of this lesson's expert review (r5.py), which found the effect.   usage: python -B crossing.py"""
import json, math, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); L6 = os.path.expanduser(os.environ.get('L6', '~/kb_data/rag/l6')); N, D = 10**6, 384; tmp = f'{L6}/crossing'; os.makedirs(tmp, exist_ok=True)
X = np.memmap(f'{L5}/docs.f32', np.float32, 'r', shape=(N, D)); Q = np.fromfile(f'{L5}/queries.f32', np.float32, 1000 * D).reshape(-1, D); out = {}
def at(rows, r=.95):
    rows = sorted(rows, key=lambda x: x['recall'])
    for a, b in zip(rows, rows[1:]):
        if a['recall'] < r <= b['recall']: w = (r - a['recall']) / (b['recall'] - a['recall']); return math.exp(math.log(a['comparisons']) * (1 - w) + math.log(b['comparisons']) * w)
def cross(n, cost):   # cost: share in percent -> comparisons inside; filter first costs n * share
    p = sorted(cost); g = [math.log(cost[x]) - math.log(n * x / 100) for x in p]
    for a, b, u, v in zip(p, p[1:], g, g[1:]):
        if u > 0 >= v: s = math.exp(math.log(a) + (math.log(b) - math.log(a)) * u / (u - v)); return dict(share=round(s, 2), allowed=round(n * s / 100), inside={str(k): round(c) for k, c in cost.items()})
for n in (62_500, 250_000):
    if not os.path.exists(f'{tmp}/links{n}'):
        subprocess.run([f'{L5}/graph', f'{L5}/docs.f32', f'{L5}/queries.f32', f'{L5}/truth_{n}.i32', str(n), 'flat', 'rule', '16', '200', '4', '1000', f'{tmp}/g{n}', '40'], check=True, capture_output=True); subprocess.run([f'{L6}/walk', 'links', f'{tmp}/g{n}', str(n), f'{tmp}/links{n}'], check=True, capture_output=True)
    Y = np.asarray(X[:n]); order = np.random.default_rng(3).permutation(n); cost = {}
    for p in (1, 2, 3, 4, 6, 8, 12):
        k = round(100 / p); own = (order % k).astype(np.int32); want = np.random.default_rng(4).integers(0, k, 1000).astype(np.int32); T = np.full((1000, 10), -1, np.int32)
        for v in np.unique(want): i = np.where(own == v)[0]; q = np.where(want == v)[0]; T[q] = i[np.argsort(-(Q[q] @ Y[i].T), 1)[:, :10]]
        for a, f in ((own, 'a'), (want, 'w'), (T, 't')): a.tofile(f'{tmp}/{f}')
        r = subprocess.run([f'{L6}/walk', 'filter', f'{L5}/docs.f32', f'{L5}/queries.f32', f'{tmp}/t', f'{tmp}/links{n}', str(n), '1000', f'{tmp}/a', f'{tmp}/w', 'inside', '10', '15', '20', '30', '40', '80', '160'], check=True, capture_output=True, text=True).stdout; c = at([json.loads(l) for l in r.splitlines()])
        if c: cost[100 / k] = c
    out[n] = cross(n, cost); print(n, out[n], flush=True)
W = [json.loads(l) for l in open(f'{HERE}/out/walks.jsonl')]; out[N] = cross(N, {p: at([r for r in W if r.get('set') == f'share_{p}' and r['how'] == 'inside']) for p in (.5, 1, 2, 5, 10)}); print(N, out[N])
t = np.load(f'{L5}/truth_1000000.npy')[:1000, :100]; I = lambda s, k: np.fromfile(f'{L6}/f_{s}_{k}.i32', np.int32)
for s in ('share_1', 'topic_own', 'topic_other'): a, w = I(s, 'attr'), I(s, 'want'); m = (a[t] == w[:, None]).sum(1); out[s] = dict(allowed_in_nearest_100=round(float(m.mean()), 2), none=round(float((m == 0).mean()), 3)); print(s, out[s])
json.dump(out, open(f'{HERE}/out/crossing.json', 'w'), indent=1)

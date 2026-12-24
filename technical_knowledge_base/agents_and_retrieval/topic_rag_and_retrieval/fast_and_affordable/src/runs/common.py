"""What lesson 20's runs share: claims, the search of lesson 8's set-up, prompts, ranges, the client for wren's server.
Large files: ~/kb_data/rag/l20. Run with ~/kb_data/rag/venv/bin/python -B; everything here is CPU except Rerank."""
import http.client, json, math, os, random, sys, time
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, ragw as W, training_claims as TC
BIG = os.path.abspath(W.path('..', 'l20')); OUT = f'{H}/../out'; os.makedirs(OUT, exist_ok=True)
s = W.scifact(); A = s.answerable; NO = [q for q in s.test if s.label(q) == 'NEI']
TEST_ABS = {d for q in s.test for d in s.rel[q]}
OTHER = TC.sets()[2] + [q for q in s.train if s.label(q) == 'NEI' and not set(s.rel[q]) & TEST_ABS]      # training claims that share no marked abstract with a test claim
def passages(ids): return [(s.docs[d]['title'], s.docs[d]['text']) for d in ids]
def prompt(q, ids): return W.prompt(s.claims[q], passages(ids), len(ids))
class Search:
    """The first stages, each timed: vector of the claim, search by meaning, search by words, merging."""
    def __init__(self):
        import torch
        torch.set_num_threads(4); self.m = W.encoder('minilm'); self.bm = W.BM25(s.texts); self.ids, self.X = W.vectors('scifact', 'minilm', 'docs')
    def __call__(self, claim):
        t = [time.perf_counter()]; tick = lambda: t.append(time.perf_counter())
        v = W.encode(self.m, [claim]); tick(); a = [d for d, _ in W.search(v, self.X, self.ids)[0]]; tick()
        b = [d for d, _ in self.bm.search(claim, 1000)]; tick(); l = [d for d, _ in W.rrf([b, a])]; tick()
        return l, dict(zip(('vector', 'by meaning', 'by words', 'merge'), np.diff(t).tolist()))
class Rerank:
    def __init__(self):
        import rerank_qwen, torch
        self.torch = torch; self.r = rerank_qwen.Reranker()
    def __call__(self, jobs):
        """jobs: [(claim text, ten ids)], all in one go; returns the lists in the new order."""
        x = self.r.score([(c, s.texts[d]) for c, l in jobs for d in l]); out = []
        for c, l in jobs: z, x = x[:len(l)], x[len(l):]; out.append([l[i] for i in sorted(range(len(l)), key=lambda i: -z[i])])
        return out
PORT = {'wren': 8720, 'small': 8721}
def body(p, model='wren', new=200, salt=None, logprobs=False):
    b = {'model': model, 'messages': [{'role': 'user', 'content': p}], 'temperature': 0, 'max_tokens': new, 'stream': True, 'stream_options': {'include_usage': True}}
    if salt: b['cache_salt'] = str(salt)
    if logprobs: b |= {'logprobs': True, 'top_logprobs': 5}
    return json.dumps(b)
def ask(p, model='wren', **k):
    """One streamed request: the answer, seconds to the first and the last word, tokens in, out and reused, chance of the first token."""
    b = body(p, model, **k); t = time.perf_counter(); c = http.client.HTTPConnection('127.0.0.1', PORT[model], timeout=600); c.request('POST', '/v1/chat/completions', b, {'Content-Type': 'application/json'}); r = c.getresponse()
    if r.status != 200: raise RuntimeError(r.read()[:500])
    text, first, last, use, lp = '', None, None, None, None
    for line in r:
        if not line.startswith(b'data: ') or line.startswith(b'data: [DONE]'): continue
        d = json.loads(line[6:])
        if d.get('usage'): use = d['usage']
        for ch in d['choices']:
            x = ch['delta'].get('content') or ''
            if x: last = time.perf_counter() - t; first = first or last; text += x
            if lp is None and ch.get('logprobs') and ch['logprobs'].get('content'): lp = math.exp(ch['logprobs']['content'][0]['logprob'])
    c.close(); assert use and first, text
    return {'answer': text.strip(), 'first': first, 'last': last, 'in': use['prompt_tokens'], 'out': use['completion_tokens'], 'reused': (use.get('prompt_tokens_details') or {}).get('cached_tokens') or 0, 'chance': lp}
def right(q, a): return W.verdict(a) == s.label(q)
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
    """Mean of x (one number per claim) in points of 100, with a 95% range from redrawing whole groups."""
    x = np.asarray(x, float); g = np.unique(np.asarray(groups), return_inverse=True)[1]; k = g.max() + 1; r = np.random.default_rng(0); sx = np.bincount(g, x, k); sn = np.bincount(g, minlength=k); m = []
    for _ in range(n): i = r.integers(0, k, k); m.append(sx[i].sum() / sn[i].sum())
    lo, hi = np.percentile(m, [2.5, 97.5]); return {'diff': round(100 * x.mean(), 1), 'low': round(100 * lo, 1), 'high': round(100 * hi, 1), 'up': int((x > 0).sum()), 'down': int((x < 0).sum()), 'of': len(x)}
def write(name, v): json.dump(v, open(f'{OUT}/{name}.json', 'w'), indent=1, ensure_ascii=False); print('wrote out/' + name + '.json')
def keep(name, v): json.dump(v, open(f'{BIG}/{name}.json', 'w'), ensure_ascii=False); print('kept', name, time.strftime('%T'), flush=True)
def load(name): return json.load(open(f'{BIG}/{name}.json'))

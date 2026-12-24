"""One search of the code with the question itself: is the right file among the first 5 pieces? BM25, MiniLM, joined, Qwen3-Embedding, by kind of question. Also ranges of the frontier model's runs, and the time of one grep over all files. Writes out/one_shot.json. CPU."""
import os, time, subprocess, statistics; os.environ['L14_LIBRARY'] = 'code'
from library import *; from l14_results import rng
Q = json.load(open(BIG + '/code_questions.json')); o = {}
def test(find): return {q['id']: q['file'] in [i.rsplit(':', 1)[0] for i in find(q['question'])[:5]] for q in Q}
lib = Library('code'); hit = {'BM25': test(lib.words), 'MiniLM': test(lib.meaning), 'joined': test(lambda q: lib.find(q, 5))}; big = Library('code', 'qwen3'); hit['Qwen3-Embedding'] = test(big.meaning); hit['BM25 and Qwen3 joined'] = test(lambda q: big.find(q, 5))
for kind, z in (('by name', 'n'), ('in other words', 'w')):
    ids = [q['id'] for q in Q if q['id'].endswith(z)]; o[kind] = {k: sum(h[i] for i in ids) for k, h in hit.items()} | {'n': len(ids)}
    for a, b in (('MiniLM', 'BM25'), ('joined', 'BM25'), ('Qwen3-Embedding', 'joined'), ('Qwen3-Embedding', 'BM25')): o[kind][f'{a} minus {b}'] = rng([int(hit[a][i]) - int(hit[b][i]) for i in ids])
t = time.perf_counter(); W.BM25({i: whole(d) for i, d in lib.docs.items()}); o['seconds to build BM25'] = round(time.perf_counter() - t, 1)
root = os.path.expanduser('~/kb_data/inference/venv/lib/python3.12/site-packages'); s = []
for q in Q:
    if q['id'].endswith('n'): t = time.perf_counter(); subprocess.run(['rg', '-n', '-j', '4', '-g', '*.py', '-g', '!**/third_party/**', q['name'], 'vllm/'], cwd=root, capture_output=True); s.append(time.perf_counter() - t)
o['one grep over all files, median seconds'] = round(statistics.median(s), 3); s = []
for q in Q[:64]: t = time.perf_counter(); lib.find(q['question'], 5); s.append(time.perf_counter() - t)
o['one joined search, median seconds (CPU)'] = round(statistics.median(s), 3)
F = {a: {x['id']: x for x in json.load(open(f'{BIG}/gen/opus.hotpot.{a}.json'))} for a in ('loop', 'same', 'one3', 'memory')}; f = o['frontier'] = {}
for k in ('right', 'both'):
    f[k] = {a: sum(bool(x.get(k)) for x in F[a].values()) for a in F}
    for b in ('same', 'one3', 'memory'): d = [int(bool(x.get(k))) - int(bool(F[b][i].get(k))) for i, x in F['loop'].items()]; f[f'loop minus {b}, {k}'] = {'range': rng(d), 'won': d.count(1), 'lost': d.count(-1)}
G = {a: {x['id']: x for x in json.load(open(f'{BIG}/gen/opus.code.{a}.json'))} for a in ('grep', 'search')}; d = [int(x['right']) - int(G['search'][i]['right']) for i, x in G['grep'].items()]
f['code, grep minus search'] = {'grep': sum(x['right'] for x in G['grep'].values()), 'search': sum(x['right'] for x in G['search'].values()), 'range': rng(d), 'won': d.count(1), 'lost': d.count(-1)}
json.dump(o, open(HERE + '/out/one_shot.json', 'w'), indent=1); print(json.dumps(o, indent=1))

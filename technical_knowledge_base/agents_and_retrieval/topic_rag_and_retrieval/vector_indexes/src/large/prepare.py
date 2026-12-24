"""Step 1 of the large set: 1,000,000 Wikipedia paragraphs (BEIR's HotpotQA corpus) and 7,405 of its questions, embedded with the course's MiniLM.
Sample: every paragraph marked for a test question, filled up with paragraphs drawn at random (seed 5), then shuffled, so that the first n rows are themselves a random sample.
Downloads (about 0.98 GB) at fixed revisions into $L5/raw; sha256 checked. GPU: about 3 minutes under the gpu1 lock.
Writes $L5/{docs.f32,queries.f32,truth.npy,ids.json} and out/sources.json.   usage: python -B prepare.py [embed|truth]"""
import hashlib, json, os, sys, time, urllib.request, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); sys.path.insert(0, HERE + '/../../../src/world')
import ragw as W
B = 'https://huggingface.co/datasets/BeIR/'
FILES = [('corpus.parquet', 'hotpotqa', 'a7e8bab212f5a89f9be1bc9b654aa6dfa317f32b', 'corpus/corpus-00000-of-00001.parquet', '23975eb1ce371778a38b49a4cc0ca23998b4e1979ee31d02b3032a3e0cd5d62e'),
         ('queries.parquet', 'hotpotqa', 'a7e8bab212f5a89f9be1bc9b654aa6dfa317f32b', 'queries/queries-00000-of-00001.parquet', 'd41577e0c9c418e7a519e8e8d8f5ebeb6cf9e180117a3db7005c49483954fa21'),
         ('test.tsv', 'hotpotqa-qrels', 'b15429e9244c8ec966985d7778427c3b1543b314', 'test.tsv', None)]
N = 1_000_000
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def sample():
    import pandas as pd
    src = []
    for f, repo, rev, name, want in FILES:
        p = f'{L5}/raw/{f}'
        if not os.path.exists(p): urllib.request.urlretrieve(f'{B}{repo}/resolve/{rev}/{name}', p)
        got = sha(p); assert want in (None, got), (f, got)
        src.append(dict(file=f, source=B + repo, revision=rev, path=name, bytes=os.path.getsize(p), sha256=got, licence='CC BY-SA 4.0 (dataset card; HotpotQA, Yang et al. 2018, over Wikipedia)'))
    c = pd.read_parquet(f'{L5}/raw/corpus.parquet'); q = pd.read_parquet(f'{L5}/raw/queries.parquet'); q = dict(zip(q['_id'].astype(str), q['text']))
    rel = {}
    for l in open(f'{L5}/raw/test.tsv').read().splitlines()[1:]:
        a, d, g = l.split('\t'); rel.setdefault(a, []).append(d) if int(g) > 0 else None
    ids = c['_id'].astype(str).to_numpy(); row = {d: i for i, d in enumerate(ids)}
    gold = sorted({row[d] for v in rel.values() for d in v}); rng = np.random.default_rng(5)
    rest = np.setdiff1d(np.arange(len(ids)), gold); pick = np.concatenate([gold, rng.choice(rest, N - len(gold), replace=False)]); rng.shuffle(pick)
    s = c.iloc[pick].reset_index(drop=True); s['_id'] = s['_id'].astype(str); s.to_parquet(f'{L5}/sample.parquet')
    qs = sorted(rel); rng.shuffle(qs)
    json.dump({'queries': qs, 'text': [q[a] for a in qs], 'rel': rel}, open(f'{L5}/queries.json', 'w'))
    json.dump(dict(files=src, corpus_rows=len(ids), sample=N, marked_paragraphs=len(gold), questions=len(qs), seed=5, model=W.EMBEDDERS['minilm']['repo'], model_revision=W.EMBEDDERS['minilm']['rev'], model_licence='Apache 2.0'), open(f'{HERE}/out/sources.json', 'w'), indent=1)
    print('sample', len(s), 'gold', len(gold), 'questions', len(qs), flush=True)
def embed():
    import pandas as pd, torch
    torch.set_num_threads(4); s = pd.read_parquet(f'{L5}/sample.parquet'); T = (s['title'].fillna('') + ' ' + s['text'].fillna('')).str.strip().tolist(); Q = json.load(open(f'{L5}/queries.json'))['text']
    m = W.encoder('minilm', 'cuda', torch.float16); t = time.time()
    X = np.concatenate([W.encode(m, T[i:i + 100_000], '', 512) for i in range(0, N, 100_000)]); t = time.time() - t; q = W.encode(m, Q, '', 512)
    for A in (X, q): A /= np.linalg.norm(A, axis=1, keepdims=True)
    assert X.shape == (N, 384) and np.isfinite(X).all()
    X.astype(np.float32).tofile(f'{L5}/docs.f32'); q.astype(np.float32).tofile(f'{L5}/queries.f32')
    print('embedded', X.shape, q.shape, round(t, 1), 's', flush=True)
def truth():
    """the exact 100 nearest for every question, for the whole set and for its first n rows (GPU)"""
    import torch
    X = torch.from_numpy(np.fromfile(f'{L5}/docs.f32', np.float32).reshape(-1, 384)).cuda(); q = torch.from_numpy(np.fromfile(f'{L5}/queries.f32', np.float32).reshape(-1, 384)).cuda()
    for n in (3_906, 15_625, 62_500, 250_000, 1_000_000):
        t = torch.cat([(b @ X[:n].T).topk(100, dim=1).indices for b in q.split(512)]).cpu().numpy().astype(np.int32); np.save(f'{L5}/truth_{n}.npy', t); t.tofile(f'{L5}/truth_{n}.i32')
    print('truth done', flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sample()
    if 'embed' in a: embed()
    if 'truth' in a: truth()

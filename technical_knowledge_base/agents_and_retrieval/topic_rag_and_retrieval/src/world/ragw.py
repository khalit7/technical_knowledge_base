"""The running world of the RAG and retrieval course: the one module every lesson imports.

    import sys; sys.path.insert(0, '<root>/src/world'); import ragw as W
    s = W.scifact()                       # s.docs {id: {'title','text'}}, s.claims {id: text}, s.test, s.train (claim ids), s.rel {claim id: {abstract id: grade}}
    s.label('1270'), s.answerable         # 'SUPPORT' | 'CONTRADICT' | 'NEI'; the 188 test claims with a verdict
    bm = W.BM25(s.texts); bm.search(s.claims['1270'], 3)
    ids, X = W.vectors('scifact', 'minilm', 'docs'); qids, Q = W.vectors('scifact', 'minilm', 'claims')
    run = W.run('scifact', 'bm25')        # {claim id: [(abstract id, score), ...]}, best first
    W.evaluate(run, s.rel, s.test)        # recall@k, hit@k, mrr@10, ndcg@10

Large files: ~/kb_data/rag/world (or $RAGW). Run with ~/kb_data/rag/venv/bin/python -B. Everything here is deterministic on the CPU."""
import json, math, os, re, types
from functools import lru_cache
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser(os.environ.get('RAGW', '~/kb_data/rag/world'))
def path(*p): return os.path.join(ROOT, *p)
def jsonl(p):
    with open(p) as f: return [json.loads(l) for l in f]

# ---------------------------------------------------------------- data
SETS = {'scifact': ('test', 'train'), 'nfcorpus': ('test', 'dev', 'train')}
def qrels(name, split):
    """{claim or question id: {document id: grade}}; rows with grade 0 are left out."""
    out = {}
    for l in open(path('raw', name, split + '.tsv')).read().splitlines()[1:]:
        q, d, g = l.split('\t')
        if int(g) > 0: out.setdefault(q, {})[d] = int(g)
    return out
@lru_cache(None)
def _beir(name):
    import pandas as pd
    c = pd.read_parquet(path('raw', name, 'corpus.parquet')); q = pd.read_parquet(path('raw', name, 'queries.parquet'))
    s = types.SimpleNamespace(name=name)
    s.docs = {str(i): {'title': t or '', 'text': x or ''} for i, t, x in zip(c['_id'], c['title'], c['text'])}
    s.texts = {i: (d['title'] + ' ' + d['text']).strip() for i, d in s.docs.items()}     # BEIR's way: title and text as one field
    s.claims = {str(i): t for i, t in zip(q['_id'], q['text'])}; s.rel = {}
    for sp in SETS[name]:
        r = qrels(name, sp); s.rel.update(r); setattr(s, sp, [i for i in s.claims if i in r])
    return s
def nfcorpus():
    """Graded labels (1 or 2). s.claims holds its questions, s.test 323 of them."""
    return _beir('nfcorpus')
@lru_cache(None)
def scifact():
    """300 test claims (SciFact's own development split), 809 train claims, 5,183 abstracts. s.rel is BEIR's marking: the abstracts the claim's annotators were given,
    whether or not they hold evidence. s.evidence {claim id: {abstract id: [{'sentences': [..], 'label': ..}]}} is SciFact's own release; s.sentences {abstract id: [..]}."""
    s = _beir('scifact'); rel = path('raw', 'scifact', 'release', 'data')
    s.evidence = {str(x['id']): x['evidence'] for f in ('claims_dev', 'claims_train') for x in jsonl(f'{rel}/{f}.jsonl')}
    s.sentences = {str(x['doc_id']): x['abstract'] for x in jsonl(f'{rel}/corpus.jsonl')}
    def label(c):
        ls = {e['label'] for es in s.evidence[c].values() for e in es}
        assert len(ls) < 2, c
        return ls.pop() if ls else 'NEI'                                                      # no evidence in the abstracts given to the annotators: "not enough information"
    s.label = label; s.answerable = [c for c in s.test if label(c) != 'NEI']
    return s
def hotpot():
    """200 two-hop questions [{id, question, answer, type, gold: [two titles], facts}] and 9,000 or so Wikipedia paragraphs {title: text}: every paragraph of 1,000 development questions (guests.py)."""
    return jsonl(path('guests', 'hotpot_questions.jsonl')), {x['title']: x['text'] for x in jsonl(path('guests', 'hotpot_paragraphs.jsonl'))}
def qasper():
    """281 papers [{id, title, text, paragraphs: [{section, start, end}]}] and their answerable questions [{id, paper, question, answers, evidence: [{start, end}]}]; offsets are characters of the paper's text (guests.py)."""
    return jsonl(path('guests', 'qasper_papers.jsonl')), jsonl(path('guests', 'qasper_questions.jsonl'))

# ---------------------------------------------------------------- words
STOP = frozenset('a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with'.split())   # Lucene's 33 English stopwords
@lru_cache(None)
def _porter():
    from nltk.stem import PorterStemmer
    return PorterStemmer()
@lru_cache(None)
def stem(w): return _porter().stem(w)
def words(text):
    """Lower case, cut at everything that is not a letter or a digit, drop 33 stopwords, Porter stems. The same as lesson 11 of the evaluation course."""
    return [stem(w) for w in re.findall(r'[a-z0-9]+', text.lower()) if w not in STOP]
class BM25:
    """BM25 with k1 = 0.9, b = 0.4 (Anserini's defaults, lesson 11's settings) over {id: text}; idf = ln(1 + (N - df + 0.5) / (df + 0.5)); numerator with (k1 + 1)."""
    def __init__(self, texts, k1=0.9, b=0.4, words=words):
        import scipy.sparse as sp
        self.ids = list(texts); self.k1, self.b, self.words = k1, b, words; self.vocab = {}; rows, cols, vals, self.len = [], [], [], []
        for i, d in enumerate(self.ids):
            tf = {}; ts = words(texts[d]); self.len.append(len(ts))
            for t in ts: tf[t] = tf.get(t, 0) + 1
            for t, c in tf.items(): rows.append(i); cols.append(self.vocab.setdefault(t, len(self.vocab))); vals.append(c)
        n = self.N = len(self.ids); L = np.array(self.len, float); self.avg = float(L.mean())
        self.tf = sp.csc_matrix((np.array(vals, float), (rows, cols)), shape=(n, len(self.vocab)))
        self.df = np.bincount(cols, minlength=len(self.vocab)); self.idf = np.log(1 + (n - self.df + 0.5) / (self.df + 0.5))
        M = self.tf.tocoo(); self.W = sp.csc_matrix((M.data * (k1 + 1) / (M.data + k1 * (1 - b + b * L[M.row] / self.avg)) * self.idf[M.col], (M.row, M.col)), shape=M.shape)
    def scores(self, claim):
        """One score per document, in the order of self.ids. A word that stands twice in the claim counts twice."""
        js = [self.vocab[t] for t in self.words(claim) if t in self.vocab]
        return np.asarray(self.W[:, js].sum(axis=1)).ravel() if js else np.zeros(self.N)
    def search(self, claim, k=10):
        """Documents that share at least one word, best first; ties in the order of the collection."""
        s = self.scores(claim); top = np.argsort(-s, kind='stable')[:k]
        return [(self.ids[i], float(s[i])) for i in top if s[i] > 0]

# ---------------------------------------------------------------- vectors
TASK = {'scifact': 'Given a scientific claim, retrieve documents that support or refute the claim', 'nfcorpus': 'Given a question, retrieve relevant documents that best answer the question'}
EMBEDDERS = {
    'minilm': dict(repo='sentence-transformers/all-MiniLM-L6-v2', rev='1110a243fdf4706b3f48f1d95db1a4f5529b4d41', dim=384, max_len=256, prefix=''),
    'bge': dict(repo='BAAI/bge-small-en-v1.5', rev='5c38ec7c405ec4b44b94cc5a9bb96e735b38267a', dim=384, max_len=512, prefix='Represent this sentence for searching relevant passages: '),
    'qwen3': dict(repo='Qwen/Qwen3-Embedding-0.6B', rev='97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3', dim=1024, max_len=1024, prefix='Instruct: {task}\nQuery:'),
}
RERANKERS = {'ce-minilm': dict(repo='cross-encoder/ms-marco-MiniLM-L6-v2', rev='233902d25c440f23af6f7d6e94d2946bac0bee0a'), 'qwen3-rr': dict(repo='Qwen/Qwen3-Reranker-0.6B', rev='e61197ed45024b0ed8a2d74b80b4d909f1255473')}
def snapshot(repo, rev):
    """The model's folder in the Hugging Face cache, where fetch.py put it. No network."""
    from huggingface_hub.constants import HF_HUB_CACHE
    p = os.path.join(HF_HUB_CACHE, 'models--' + repo.replace('/', '--'), 'snapshots', rev)
    if not os.path.exists(p + '/config.json'): raise SystemExit(f'{repo} at {rev} is not in the cache: run fetch.py')
    return p
def encoder(name, device='cpu', dtype=None):
    """The sentence-transformers model: float32 unless told otherwise. Documents get no prefix, claims get prefix(name, set)."""
    import torch
    from sentence_transformers import SentenceTransformer
    e = EMBEDDERS[name]; m = SentenceTransformer(snapshot(e['repo'], e['rev']), device=device, model_kwargs={'dtype': dtype or torch.float32}); m.max_seq_length = e['max_len']
    return m
def prefix(name, set='scifact'): return EMBEDDERS[name]['prefix'].replace('{task}', TASK[set])
def encode(m, texts, prompt='', batch=64): return np.asarray(m.encode(list(texts), prompt=prompt or None, batch_size=batch, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False), np.float32)
def vectors(set, name, which):
    """(ids, float32 rows of length 1) made by embed.py; which = 'docs' or 'claims' (test and train). Dot product = cosine."""
    d = path('emb', set, name); ids = json.load(open(f'{d}/{which}_ids.json')); X = np.load(f'{d}/{which}.npy')
    assert len(ids) == len(X), d
    return ids, X
def search(Q, X, ids, k=1000):
    """Exact search: every claim against every document. One list of (id, cosine) per row of Q, best first, ties in the order of the collection."""
    S = Q @ X.T; top = np.argsort(-S, axis=1, kind='stable')[:, :k]
    return [[(ids[j], float(S[i, j])) for j in t] for i, t in enumerate(top)]

# ---------------------------------------------------------------- fusion, runs, metrics
def rrf(lists, k=60, depth=100):
    """Reciprocal rank fusion of ranked id lists: the sum of 1 / (k + rank), rank from 1. Ties keep the order of first appearance."""
    s = {}
    for l in lists:
        for r, d in enumerate(l, 1): s[d] = s.get(d, 0) + 1 / (k + r)
    return sorted(s.items(), key=lambda x: -x[1])[:depth]
def run(set, name):
    """A kept run, {claim id: [(document id, score), ...]}: bm25, minilm, bge, qwen3 (top 1,000), rrf-* and *+ce-minilm, *+qwen3-rr (retrieve.py, rerank.py)."""
    return {q: [(d, s) for d, s in l] for q, l in json.load(open(path('runs', set, name + '.json'))).items()}
def save_run(set, name, r):
    os.makedirs(path('runs', set), exist_ok=True); json.dump({q: [[d, round(float(s), 6)] for d, s in l] for q, l in r.items()}, open(path('runs', set, name + '.json'), 'w'))
def one(ranked, rel, ks=(1, 3, 5, 10, 20, 100)):
    """The numbers of one claim. ranked: ids, best first; rel: {id: grade}. trec_eval's definitions: gain = grade, discount log2(rank + 1), the ideal list holds every marked document."""
    g = [rel.get(d, 0) for d in ranked]; m = {}
    for k in ks: hits = sum(x > 0 for x in g[:k]); m[f'recall@{k}'] = hits / len(rel); m[f'hit@{k}'] = float(hits > 0); m[f'precision@{k}'] = hits / k
    first = next((i for i, x in enumerate(g[:10], 1) if x > 0), None); m['mrr@10'] = 1 / first if first else 0.0
    dcg = lambda v: sum(x / math.log2(i + 1) for i, x in enumerate(v, 1)); m['ndcg@10'] = dcg(g[:10]) / dcg(sorted(rel.values(), reverse=True)[:10])
    return m
def evaluate(r, rel, ids):
    """Means over ids; a claim with no list counts 0."""
    rows = [one([x[0] if isinstance(x, (tuple, list)) else x for x in r.get(q, [])], rel[q]) for q in ids]
    return {k: round(float(np.mean([x[k] for x in rows])), 4) for k in rows[0]}
def paired(a, b, n=10000, seed=0):
    """Mean of b - a over the same claims and its 95% interval: bootstrap over claims."""
    d = np.asarray(b, float) - np.asarray(a, float); i = np.random.default_rng(seed).integers(0, len(d), (n, len(d))); lo, hi = np.percentile(d[i].mean(1), [2.5, 97.5])
    return {'diff': round(float(d.mean()), 4), 'low': round(float(lo), 4), 'high': round(float(hi), 4)}

# ---------------------------------------------------------------- wren
GENERATOR = ('Qwen/Qwen2.5-7B-Instruct', 'a09a35458c702b33eeacc393d103063234e8bc28')
NUMBER = {1: 'one passage', 2: 'two passages', 3: 'three passages', 5: 'five passages', 10: 'ten passages'}
START = 'Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer'
def prompt(claim, passages=None, say=None):
    """wren's prompt. passages: [(title, text)], or None: from memory. With passages it is lesson 11's prompt, word for word."""
    if passages is None: return f'Is the following scientific claim supported or contradicted by scientific evidence?\nClaim: {claim}\n{START}".'
    ctx = '\n\n'.join(f'passage {i}: {t}. {x}' for i, (t, x) in enumerate(passages, 1))
    return (f'Is the following scientific claim supported or contradicted by the passages?\nClaim: {claim}\n{START} based on given passages", and name the passage you rely on.'
            f'\nBear in mind that your response should be strictly based on the following {NUMBER[say or len(passages)]}:\n{ctx}')
def verdict(answer):
    """SUPPORT, CONTRADICT, NEI (it says it cannot answer) or OTHER, from the first word."""
    a = answer.strip().lower()
    return next((v for k, v in (('supported', 'SUPPORT'), ('contradicted', 'CONTRADICT'), ('unable', 'NEI')) if a.startswith(k)), 'OTHER')
def cited(answer): return sorted({int(n) for n in re.findall(r'passages?\s+(\d+)', answer, re.I)} | {int(n) for n in re.findall(r'passages?\s+\d+(?:,\s*\d+)*,?\s+and\s+(\d+)', answer, re.I)})
class Wren:
    """Qwen2.5-7B-Instruct, bfloat16, greedy, at most 200 new tokens. Needs a GPU of 24 GB (under the lock)."""
    def __init__(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        p = snapshot(*GENERATOR); self.torch = torch; self.tok = AutoTokenizer.from_pretrained(p); self.tok.padding_side = 'left'
        self.m = AutoModelForCausalLM.from_pretrained(p, dtype=torch.bfloat16).to('cuda').eval()
    def answer(self, prompts, batch=24, log=True):
        """One {'answer', 'prompt_tokens'} per prompt, in order. Batches are padded, so in bfloat16 the batch a prompt sits in can change a word."""
        out = []
        for i in range(0, len(prompts), batch):
            x = self.tok([self.tok.apply_chat_template([{'role': 'user', 'content': p}], add_generation_prompt=True, tokenize=False) for p in prompts[i:i + batch]], return_tensors='pt', padding=True).to('cuda')
            with self.torch.no_grad(): y = self.m.generate(**x, max_new_tokens=200, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=self.tok.pad_token_id)
            out += [{'answer': self.tok.decode(t[x['input_ids'].shape[1]:], skip_special_tokens=True).strip(), 'prompt_tokens': int(a.sum())} for t, a in zip(y, x['attention_mask'])]
            if log: print('answered', len(out), 'of', len(prompts), flush=True)
        return out

def write(name, value):
    """An output file of the repository: src/world/out/<name>.json."""
    os.makedirs(f'{HERE}/out', exist_ok=True); json.dump(value, open(f'{HERE}/out/{name}.json', 'w'), indent=1, ensure_ascii=False); print('wrote out/' + name + '.json')

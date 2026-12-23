"""Lesson 11: the items the faithfulness judge (judge.py) and the NLI checker (nli.py) grade, in $L11/judge_items.jsonl.
- kind "wren": wren's answers (Qwen2.5-7B-Instruct, BM25 top 3) to 150 of the 300 SciFact claims, drawn at random
  (seed 0) within each label (62 SUPPORT, 32 CONTRADICT, 56 NEI: half of each, rounded).
- kind "extra": the worked examples not in that draw: claim 54's BM25 answer, and the hybrid's answers to claims 54,
  540 and 1270 (ids wren-54, wrenh-54, wrenh-540, wrenh-1270).
- kind "rt": 140 RAGTruth question-answering responses from the test split, quality "good": 70 with at least one
  annotated hallucinated span and 70 without, drawn at random (seed 0); all six generators appear.
- kind "rt_long": the first 40 of those (20 with spans, 20 without), each with ten passages from other RAGTruth
  questions appended after its own three (13 passages), to see whether verdicts move with context length.
Usage: python3 items.py"""
import json, os, random, re
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
D = f'{L11}/data'
C = {}
for l in open(f'{D}/beir/scifact/corpus.jsonl'):
    d = json.loads(l); C[d['_id']] = d
claims = {str(x['id']): x for x in map(json.loads, open(f'{D}/rel/data/claims_dev.jsonl'))}
def label(x):
    ls = {e['label'] for d in x['evidence'].values() for e in d}
    return ls.pop() if ls else 'NEI'
G = json.load(open(f'{L11}/gen/7b.json'))['answers']
REQ = ('Is the following scientific claim supported or contradicted by the passages?\nClaim: {c}\nAnswer in one or two sentences, '
       'starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on.')
rng = random.Random(0); items = []
for lab in ('SUPPORT', 'CONTRADICT', 'NEI'):
    ids = sorted((q for q in claims if label(claims[q]) == lab), key=int)
    for q in sorted(rng.sample(ids, round(len(ids) / 2)), key=int):
        a = G[q]['bm25']
        items.append({'id': f'wren-{q}', 'kind': 'wren', 'request': REQ.format(c=claims[q]['claim']),
                      'passages': [f'{C[d]["title"]}. {C[d]["text"]}' for d in a['ids']], 'answer': a['answer']})
for iid, q, ctx in (('wren-54', '54', 'bm25'), ('wrenh-54', '54', 'hybrid'), ('wrenh-540', '540', 'hybrid'), ('wrenh-1270', '1270', 'hybrid')):
    a = G[q][ctx]
    items.append({'id': iid, 'kind': 'extra', 'request': REQ.format(c=claims[q]['claim']),
                  'passages': [f'{C[d]["title"]}. {C[d]["text"]}' for d in a['ids']], 'answer': a['answer']})
R = [json.loads(l) for l in open(f'{D}/ragtruth/response.jsonl')]
S = {x['source_id']: x for x in map(json.loads, open(f'{D}/ragtruth/source_info.jsonl'))}
qa = [r for r in R if S[r['source_id']]['task_type'] == 'QA' and r['split'] == 'test' and r['quality'] == 'good']
def passages(src):
    return [p.strip() for p in re.split(r'passage \d+:', S[src]['source_info']['passages']) if p.strip()]
rng = random.Random(0)
hal = sorted(rng.sample([r for r in qa if r['labels']], 70), key=lambda r: int(r['id']))
ok = sorted(rng.sample([r for r in qa if not r['labels']], 70), key=lambda r: int(r['id']))
for r in hal + ok:
    items.append({'id': f'rt-{r["id"]}', 'kind': 'rt', 'request': S[r['source_id']]['source_info']['question'],
                  'passages': passages(r['source_id']), 'answer': r['response']})
others = sorted({r['source_id'] for r in qa})
for r in hal[:20] + ok[:20]:
    pool = [s for s in others if s != r['source_id']]
    extra = [p for s in rng.sample(pool, 4) for p in passages(s)][:10]
    items.append({'id': f'rtlong-{r["id"]}', 'kind': 'rt_long', 'request': S[r['source_id']]['source_info']['question'],
                  'passages': passages(r['source_id']) + extra, 'answer': r['response']})
# kind "depth10" (review round 3): the 31 claims without enough information that wren abstained on correctly at k = 3
# and gave a verdict on at k = 10; the judge checks the k = 10 verdict against its ten passages, to see how much of the
# "cost of depth" is verdicts the passages support (evidence in abstracts nobody marked) rather than unsupported answers.
GD = json.load(open(f'{L11}/gen/7b_depth.json'))['answers']
def verdict(a):
    a = a.strip().lower()
    return 'SUPPORT' if a.startswith('supported') else 'CONTRADICT' if a.startswith('contradicted') else 'NEI' if a.startswith('unable') else 'OTHER'
for q in sorted(claims, key=int):
    if label(claims[q]) == 'NEI' and verdict(G[q]['bm25']['answer']) == 'NEI' and verdict(GD[q]['k10']['answer']) != 'NEI':
        a = GD[q]['k10']
        items.append({'id': f'depth10-{q}', 'kind': 'depth10', 'request': REQ.format(c=claims[q]['claim']),
                      'passages': [f'{C[d]["title"]}. {C[d]["text"]}' for d in a['ids']], 'answer': a['answer']})
with open(f'{L11}/judge_items.jsonl', 'w') as f:
    for it in items: f.write(json.dumps(it) + '\n')
from collections import Counter
print(Counter(it['kind'] for it in items), Counter(len(it['passages']) for it in items))

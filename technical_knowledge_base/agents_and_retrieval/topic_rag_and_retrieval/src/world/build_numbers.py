"""Step 9. numbers.json from out/*.json: {"about", part: {"made by", "values"}}. Deterministic; no models. Usage: $P build_numbers.py"""
import json, ragw as W
PARTS = {'sets': 'guests.py', 'embed': 'embed.py', 'retrieval': 'retrieve.py', 'rerank': 'rerank.py', 'gaps': 'gaps.py', 'answers': 'answers.py, counted by analyse.py', 'tiny': 'tiny.py', 'tiny_models': 'tiny.py models'}
PUBLISHED = {'made by': 'typed here from the sources; opened 2026-12-23 unless a date is given', 'values': {
    'scifact nDCG@10': {'BM25, Elasticsearch, title and text as two fields (BEIR paper, Table 2; as quoted in ../data/README.md, 2026-10-13)': 0.665, 'BM25, Anserini, two fields (castorini/anserini, beir-v1.0.0-scifact.multifield.md)': 0.6647, 'BM25, Anserini, one field, our setting (the same, .flat.md)': 0.6789, 'minilm (MTEB results repository, mteb 1.12.75)': 0.64508, 'bge (MTEB results repository, mteb 1.20.0)': 0.71273, 'qwen3 (MTEB results repository, mteb 1.38.9)': 0.69718, 'BM25 top 100 + ce-minilm (BEIR paper, Table 2; as quoted in ../data/README.md)': 0.688},
    'scifact recall@100': {'BM25, Anserini, one field': 0.9253, 'minilm (MTEB)': 0.925, 'bge (MTEB)': 0.945, 'qwen3 (MTEB)': 0.96},
    'nfcorpus nDCG@10': {'BM25, Anserini, one field': 0.3218, 'minilm (MTEB)': 0.31594, 'bge (MTEB)': 0.34264, 'qwen3 (MTEB)': 0.36709}}}
def dump(v, pad=0, deep=3):
    if isinstance(v, dict) and v and deep > 0: return '{\n' + ',\n'.join(' ' * (pad + 1) + json.dumps(k, ensure_ascii=False) + ': ' + dump(u, pad + 1, deep - 1) for k, u in v.items()) + '\n' + ' ' * pad + '}'
    return json.dumps(v, ensure_ascii=False)
def numbers():
    out = {'about': 'Canonical numbers of the running world of the RAG and retrieval course. Written by build_numbers.py; quote from here. Metrics are means over claims, trec_eval definitions. "all" = the 300 test claims (what BEIR reports), "answerable" = the 188 with a verdict. Seconds are rough, one run, RTX 5090.'}
    for k, by in PARTS.items():
        v = json.load(open(f'{W.HERE}/out/{k}.json'))
        if k == 'answers': v['where BM25 hurts wren'] = {a: b for a, b in v['where BM25 hurts wren'].items() if a != 'claims'} | {'claims': [c['id'] for c in v['where BM25 hurts wren']['claims']], 'texts': 'out/answers.json'}
        out[k] = {'made by': by, 'values': v}
    return out | {'published': PUBLISHED}
def text(): return dump(numbers()) + '\n'
if __name__ == '__main__': s = text(); json.loads(s); open(W.HERE + '/numbers.json', 'w').write(s); print('numbers.json', len(s) // 1000, 'kB')

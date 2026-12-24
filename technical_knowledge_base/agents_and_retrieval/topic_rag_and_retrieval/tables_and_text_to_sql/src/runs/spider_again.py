"""The old page's schema retrieval, run again on this machine: 100 questions of Spider 1.0 (its sample), 81 tables of 20 databases in one pool, bge-small; tokens as Qwen's tokenizer counts the CREATE TABLE statements."""
from common import *
if __name__ == '__main__':
    import ragw as W; from transformers import AutoTokenizer
    G = os.path.join(HERE, '../../../graphrag_and_structured_retrieval/src/data'); S = json.load(open(G + '/sql_set.json'))['rows']; sch = json.load(open(G + '/spider_schema.json')); sch = sch.get('schemas', sch); old = json.load(open(G + '/schema_ret.json'))
    tj = {x['db_id']: x for x in json.load(open(BIG + '/spider/spider_data/tables.json'))}; docs, keys = [], []; tok = AutoTokenizer.from_pretrained(W.snapshot('Qwen/Qwen3-Embedding-0.6B', W.EMBEDDERS['qwen3']['rev']))
    dbs = sorted({r['db'] for r in S}); assert len(dbs) == 20
    for db in dbs:
        t = tj[db]
        for ti, n in enumerate(t['table_names_original']): docs.append(f"{t['table_names'][ti]} in {db.replace('_', ' ')}: {', '.join(c for k, c in t['column_names'] if k == ti)}"); keys.append((db, n.lower()))
    m = W.encoder('bge'); V = W.encode(m, [r['question'] for r in S], W.prefix('bge')) @ W.encode(m, docs).T; gold = [{(r['db'], t.lower()) for t in r['tables']} for r in S]; out = {'tables': len(docs), 'questions': len(S)}
    for k in (1, 3, 5, 10): out[f'all in first {k}'] = sum(g <= {keys[i] for i in np.argsort(-v)[:k]} for g, v in zip(gold, V))
    n = {(d, t.lower()): len(tok.encode(q, add_special_tokens=False)) for d in dbs for t, q in sch[d].items()}; top = [np.argsort(-v)[:5] for v in V]
    out['tokens of the first 5'] = round(float(np.mean([sum(n[keys[i]] for i in t) for t in top]))); out['tokens of all'] = sum(n[k] for k in keys)
    json.dump(out, open(OUT + '/spider_again.json', 'w'), indent=1); print(json.dumps(out))

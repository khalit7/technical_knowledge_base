"""Run 1 and the story. wren's 40 questions, answered from records that a search brings (first 3, 10, 50), from all 339 records in the prompt, and by a query. 'prep' (CPU): the searches; 'run' (server)."""
from common import *
from wren_questions import references
NOTE = 'Each row of verdicts is one claim together with one study that it cites, so a claim can stand in several rows. NONE means that the study does not settle the claim.'
def records(): return run_sql('wren', 'SELECT v.claim_id, c.claim, v.study_id, s.title, s.journal, s.year, v.verdict FROM verdicts v JOIN claims c ON c.claim_id=v.claim_id JOIN studies s ON s.study_id=v.study_id ORDER BY v.claim_id, v.study_id')[0]
def line(r): return f'Claim {r[0]}: "{r[1]}" Study {r[2]}: "{r[3]}", {r[4] or "journal unknown"}, {r[5] or "year unknown"}. Verdict: {r[6]}.'
def read_prompt(question, recs, head='These are the records that a search in our collection found'):
    return f'{head}:\n\n' + '\n'.join(f'[{i}] {t}' for i, t in enumerate(recs, 1)) + f'\n\nQuestion: {question}\n\nAnswer from the records above. If they do not hold the answer, say so. End with one line that has only "Answer: " and the value.'
STORY = 'How many of our claims are contradicted by a study from after 2010?'
def prep():
    import ragw as W
    T = [line(r) for r in records()]; Q = references(); qs = [x['question'] for x in Q]; m = W.encoder('minilm'); o = W.search(W.encode(m, qs), W.encode(m, T), list(range(len(T))), 339); bm = W.BM25(dict(enumerate(T)))
    R = [[i for i, _ in W.rrf([[i for i, _ in bm.search(q, 339)], [i for i, _ in l]], depth=339)] for q, l in zip(qs, o)]
    s = W.scifact(); ids, X = W.vectors('scifact', 'minilm', 'docs'); v = W.search(W.encode(m, [STORY]), X, ids, 1000)[0]; b = W.BM25(s.texts).search(STORY, 1000); top = [d for d, _ in W.rrf([[d for d, _ in b], [d for d, _ in v]])[:3]]
    import inspect; doc = [{'id': d, 'text': s.texts[d] if isinstance(s.texts[d], str) else str(s.texts[d])} for d in top]
    json.dump({'records': T, 'found': R, 'abstracts': doc}, open(OUT + '/wren_search.json', 'w'), indent=0); print(len(T), np.mean([len(t.split()) for t in T])); [print(d['id'], d['text'][:300]) for d in doc]; print([T[i][:120] + ' ... ' + T[i][-60:] for i in R[0][:5]])
def run():
    S = json.load(open(OUT + '/wren_search.json')); Q = references(); T = S['records']; out = {}
    for k in (3, 10, 50): out[f'top{k}'] = ask_all([read_prompt(x['question'], [T[i] for i in f[:k]]) for x, f in zip(Q, S['found'])], max_tokens=1500)
    out['all'] = ask_all([read_prompt(x['question'], T, 'These are all records of our collection') for x in Q], max_tokens=1500, workers=8)
    for a, (v, n) in {'sql_schema': (False, ''), 'sql_values': (True, ''), 'sql_note': (False, NOTE), 'sql_both': (True, NOTE)}.items(): out[a] = ask_all([sql_prompt(x['question'], schema('wren', values=v), n) for x in Q])
    words = []
    for x, y in zip(Q, out['sql_both']):
        r, e = run_sql('wren', sql_of(y['text'])); words.append(ask(f"Question: {x['question']}\n\nThis query was run on our database:\n{sql_of(y['text'])}\n\nResult:\n{e or r[:20]}\n\nAnswer the question in one sentence."))
    out['words'] = words
    out['story_abstracts'] = [ask('Passages from our library:\n\n' + '\n\n'.join(f"[{i}] {d['text']}" for i, d in enumerate(S['abstracts'], 1)) + f'\n\nQuestion: {STORY}\n\nAnswer in one or two sentences.')]
    save('wren', out)
if __name__ == '__main__': {'prep': prep, 'run': run}[sys.argv[1]]()

"""wren's answers for PLAN.md, question 6, and wren's own model as a reranker, question 7. GPU, under a card's lock:
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=1 HF_HUB_OFFLINE=1 nice -n 15 ~/kb_data/rag/venv/bin/python -B wren_answers.py why|judge|merged
Needs score.py's part new. Writes $RAGW/../l8/wren_why.json, llm_rerank.json and, for question 8 (the merged list, reranked), wren_merged.json (every answer); measure.py counts."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/src/world', f'{T}/src/lesson0']
import ragw as W, training_claims as TC
O = W.path('..', 'l8'); s = W.scifact(); new = TC.sets()[2]; three = lambda l: [d for d, _ in l[:3]]; P = lambda i: [(s.docs[d]['title'], s.docs[d]['text']) for d in i]
def reordered(qs):
    """BM25's hundred of each claim with the large reranker's scores, best first."""
    if qs is s.test: return W.run('scifact', 'bm25'), W.run('scifact', 'bm25+qwen3-rr')
    bm = W.BM25(s.texts); B = {q: bm.search(s.claims[q], 100) for q in qs}; sc = {}
    for q, d, x in json.load(open(f'{O}/new_large.json')): sc.setdefault(q, {})[d] = x
    return B, {q: sorted(((d, sc[q][d]) for d, _ in B[q]), key=lambda x: -x[1]) for q in qs}
def four(B, R, q):
    b, r = three(B[q]), three(R[q]); pb = {d: i for i, (d, _) in enumerate(B[q])}; pr = {d: i for i, (d, _) in enumerate(R[q])}
    return {'BB': b, 'BR': sorted(b, key=pr.get), 'RB': sorted(r, key=pb.get), 'RR': r}      # whose three, whose order
def merged():
    """The first three of the merged list for all 620 claims: as it was, and after the large reranker has read its first 10 or 100."""
    bm = W.BM25(s.texts); d, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}; ids = lambda l: [x for x, _ in l]
    J = {q: ids(l) for q, l in W.run('scifact', 'rrf-minilm').items()} | {q: ids(W.rrf([ids(bm.search(s.claims[q], 1000)), ids(m)])) for q, m in zip(new, W.search(Q[[at[q] for q in new]], X, d, 1000))}; sc = {}
    for f in (W.path('rerank', 'qwen3-rr.json'), f'{O}/new_large.json'):
        for q, i, x in json.load(open(f)): sc.setdefault(q, {})[i] = x
    return {q: {'as': J[q][:3], **{str(K): sorted(J[q][:K], key=lambda i: -sc[q][i])[:3] for K in (10, 100)}} for q in s.test + new}
if __name__ == '__main__' and sys.argv[1] == 'merged':
    use = merged(); G = lambda *p: json.load(open(W.path(*p))); old = G('gen', 'wren.json')['answers']; l7 = G('..', 'l7', 'wren_l7.json')['answers']; ref = lambda q: old[q]['rrf-minilm'] if q in old else l7[q]['rrf']
    assert all(ref(q)['ids'] == v['as'] for q, v in use.items()); jobs = {(q, tuple(v[k])): W.prompt(s.claims[q], P(v[k]), 3) for q, v in use.items() for k in ('10', '100') if v[k] != v['as']}; todo = list(jobs); done = {}; print(len(jobs), 'prompts', flush=True)
    if sys.argv[2:] == ['count']: sys.exit()
    w = W.Wren(); w.torch.set_num_threads(4)
    for a in range(0, len(todo), 240):
        for (q, i), r in zip(todo[a:a + 240], w.answer([jobs[k] for k in todo[a:a + 240]], log=False)): done['|'.join((q, *i))] = r
        json.dump({'model': W.GENERATOR, 'dtype': 'bfloat16', 'batch': 24, 'done': len(done), 'of': len(todo), 'three': use, 'as it was': {q: ref(q)['answer'] for q in use}, 'answers': done}, open(f'{O}/wren_merged.json', 'w'), ensure_ascii=False); print('saved', len(done), 'of', len(todo), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'why':
    jobs = {}; use = {}
    for qs in (s.test, new):
        B, R = reordered(qs)
        for q in qs: use[q] = four(B, R, q)
    for q, v in use.items():
        for k, i in v.items():
            if (k in ('BR', 'RB') or q not in set(s.test)): jobs.setdefault((q, tuple(i)), W.prompt(s.claims[q], P(i), 3))
    G = f'{O}/wren_why.json'; done = json.load(open(G))['answers'] if os.path.exists(G) else {}; todo = [k for k in jobs if '|'.join((k[0], *k[1])) not in done]; print(len(jobs), 'prompts', len(todo), 'to do', flush=True)
    w = W.Wren(); w.torch.set_num_threads(4)
    for a in range(0, len(todo), 240):
        for (q, i), r in zip(todo[a:a + 240], w.answer([jobs[k] for k in todo[a:a + 240]], log=False)): done['|'.join((q, *i))] = r
        json.dump({'model': W.GENERATOR, 'dtype': 'bfloat16', 'batch': 24, 'four': use, 'answers': done}, open(G, 'w'), ensure_ascii=False); print('saved', a + 240, 'of', len(todo), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'judge':
    B = W.run('scifact', 'bm25'); w = W.Wren(); torch = w.torch; torch.set_num_threads(4); tok = w.tok; res = {'point': {}, 'list': {}, 'calls': 0, 'faulty': 0, 'left out': 0, 'example calls': {}}
    # point by point: the large reranker's words in wren's chat form, logit of "yes" minus "no" for the first word of the answer
    y, n = (tok.convert_tokens_to_ids(x) for x in ('yes', 'no')); assert None not in (y, n) and y != tok.unk_token_id
    SYS = 'Judge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".'
    form = lambda m: tok.apply_chat_template(m, add_generation_prompt=True, tokenize=False); J = [(q, d) for q in s.answerable for d, _ in B[q][:20]]
    tx = [form([{'role': 'system', 'content': SYS}, {'role': 'user', 'content': f'<Instruct>: {W.TASK["scifact"]}\n<Query>: {s.claims[q]}\n<Document>: {s.texts[d]}'}]) for q, d in J]; order = sorted(range(len(tx)), key=lambda i: len(tx[i])); top = 0
    for a in range(0, len(order), 24):
        b = order[a:a + 24]; x = tok([tx[i] for i in b], return_tensors='pt', padding=True).to('cuda')
        with torch.inference_mode(): z = w.m(**x, logits_to_keep=1).logits[:, -1].float()
        top += int(sum(int(t) in (y, n) for t in z.argmax(1)))
        for i, v in zip(b, (z[:, y] - z[:, n]).tolist()): res['point'].setdefault(J[i][0], {})[J[i][1]] = round(v, 4)
    res['point: first choice is yes or no'] = [top, len(J)]; print('point done', res['point: first choice is yes or no'], flush=True); json.dump(res, open(f'{O}/llm_rerank.json', 'w'))
    # by list: RankGPT's prompt (Sun et al. 2023), window 10, step 5, from the bottom
    def ask(q, ds):
        m = [{'role': 'system', 'content': 'You are RankGPT, an intelligent assistant that can rank passages based on their relevancy to the query.'}, {'role': 'user', 'content': f'I will provide you with {len(ds)} passages, each indicated by number identifier []. \nRank the passages based on their relevance to query: {s.claims[q]}.'}, {'role': 'assistant', 'content': 'Okay, please provide the passages.'}]
        for i, d in enumerate(ds, 1): m += [{'role': 'user', 'content': f'[{i}] {s.texts[d]}'}, {'role': 'assistant', 'content': f'Received passage [{i}].'}]
        return m + [{'role': 'user', 'content': f'Search Query: {s.claims[q]}. \nRank the {len(ds)} passages above based on their relevance to the search query. The passages should be listed in descending order using identifiers. The most relevant passages should be listed first. The output format should be [] > [], e.g., [1] > [2]. Only response the ranking results, do not say any word or explain.'}]
    cur = {q: [d for d, _ in B[q][:20]] for q in s.answerable}; log = {q: [cur[q][:]] for q in cur}
    for lo in (10, 5, 0):
        qs = [q for q in s.answerable if len(cur[q]) > lo + 1]
        for a in range(0, len(qs), 8):
            b = qs[a:a + 8]; x = tok([form(ask(q, cur[q][lo:lo + 10])) for q in b], return_tensors='pt', padding=True).to('cuda')
            with torch.no_grad(): o = w.m.generate(**x, max_new_tokens=80, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
            r = [tok.decode(t[x['input_ids'].shape[1]:], skip_special_tokens=True) for t in o]
            for q, t in zip(b, r):
                win = cur[q][lo:lo + 10]; got = []; [got.append(int(v) - 1) for v in re.findall(r'\[(\d+)\]', t) if 0 < int(v) <= len(win) and int(v) - 1 not in got]
                miss = [i for i in range(len(win)) if i not in got]; res['calls'] += 1; res['faulty'] += bool(miss); res['left out'] += len(miss); cur[q][lo:lo + 10] = [win[i] for i in got + miss]; log[q].append(cur[q][:])
                if q in ('1024', '1088'): res['example calls'].setdefault(q, []).append([lo + 1, t])
        print('window from', lo + 1, 'done', flush=True)
    res['list'] = cur; res['steps'] = log; json.dump(res, open(f'{O}/llm_rerank.json', 'w')); print({k: res[k] for k in ('calls', 'faulty', 'left out', 'example calls')})

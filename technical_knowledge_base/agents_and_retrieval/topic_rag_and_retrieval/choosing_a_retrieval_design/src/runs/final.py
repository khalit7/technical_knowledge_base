"""PLAN.md: wren at the start and at the end of the course. GPU, under gpu1: gpu.sh. Answers and lists go to ~/kb_data/rag/l21/; count.py counts."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/the_grounded_answer/src/runs', f'{T}/rerankers_and_late_interaction/src/runs', f'{T}/src/world', f'{T}/src/lesson0']
import common as C, ragw as W
s, M = C.s, C.merged(); O = os.path.abspath(W.path('..', 'l21')); ALL = s.test + C.EV2 + C.NO2; F = json.load(open(f'{T}/the_grounded_answer/src/runs/chosen.json'))['wording']; assert F == 'F' and len(ALL) == 675
bm = W.BM25(s.texts); B = {q: [d for d, _ in bm.search(s.claims[q], 100)] for q in ALL}; saved = W.run('scifact', 'bm25'); assert all(B[q][:3] == [d for d, _ in saved[q][:3]] for q in s.test)
def ranked():
    """The merged list's first ten, best first by the large reranker: the scores of lesson 8 where they exist, new ones for the rest."""
    p = f'{O}/rerank_new.json'; sc = {}
    for f in (W.path('rerank', 'qwen3-rr.json'), W.path('..', 'l8', 'new_large.json')):
        for q, d, x in json.load(open(f)): sc.setdefault(q, {})[d] = x
    miss = [(q, d) for q in ALL for d in M[q][:10] if d not in sc.get(q, {})]; print(len(miss), 'pairs to score', flush=True)
    if not os.path.exists(p):
        import rerank_qwen; m = rerank_qwen.Reranker(); v = m.score([(s.claims[q], s.texts[d]) for q, d in miss], 'scifact'); assert len(v) == len(miss); json.dump([[q, d, float(x)] for (q, d), x in zip(miss, v)], open(p, 'w'))
        del m; import gc, torch; gc.collect(); torch.cuda.empty_cache()
    new = json.load(open(p)); assert [(q, d) for q, d, _ in new] == miss
    for q, d, x in new: sc.setdefault(q, {})[d] = x
    return {q: sorted(M[q][:10], key=lambda d: -sc[q][d]) for q in ALL}
R = ranked(); l8 = json.load(open(W.path('..', 'l8', 'wren_merged.json')))['three']; print('first three as in lesson 8:', sum(R[q][:3] == l8[q]['10'] for q in s.test), 'of 300')
json.dump({'bm25': {q: B[q][:3] for q in ALL}, 'end': R}, open(f'{O}/lists.json', 'w'))
w = W.Wren(); torch = w.torch; torch.set_num_threads(4)
def ask(name, jobs, new_tokens, per):
    p = f'{O}/{name}.json'; out = {}; t = time.time()
    for a in range(0, len(jobs), per):
        b = jobs[a:a + per]; x = w.tok([w.tok.apply_chat_template([{'role': 'user', 'content': j[1]}], add_generation_prompt=True, tokenize=False) for j in b], return_tensors='pt', padding=True).to('cuda')
        with torch.no_grad(): y = w.m.generate(**x, max_new_tokens=new_tokens, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=w.tok.pad_token_id)
        for (q, _, ids), z, k in zip(b, y, x['attention_mask'].sum(1).tolist()):
            z = z[x['input_ids'].shape[1]:]; txt = w.tok.decode(z, skip_special_tokens=True).strip(); out[q] = {'answer': txt, 'ids': ids, 'read': k, 'written': len(w.tok(txt)['input_ids'])}
        json.dump(out, open(p, 'w'), ensure_ascii=False)
    print(name, len(out), 'answers', round(time.time() - t), 's', flush=True); assert len(out) == len(jobs)
ask('start', [(q, C.old(s.claims[q], C.passages(B[q][:3])), B[q][:3]) for q in ALL], 220, 24)
ask('end', [(q, C.new(s.claims[q], C.passages(R[q][:3]), wording=F), R[q][:3]) for q in ALL], 700, 24)

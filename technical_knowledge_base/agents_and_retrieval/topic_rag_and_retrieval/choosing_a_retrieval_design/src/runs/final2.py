"""PLAN.md, second run: the recommended start, and words + reranker, both with the four-line prompt. GPU, under gpu1: gpu.sh final2.py. Writes to ~/kb_data/rag/l21/."""
import gc, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/the_grounded_answer/src/runs', f'{T}/rerankers_and_late_interaction/src/runs', f'{T}/src/world', f'{T}/src/lesson0']
import common as C, ragw as W
s = C.s; O = os.path.abspath(W.path('..', 'l21')); ALL = s.test + C.EV2 + C.NO2; assert len(ALL) == 675
bm = W.BM25(s.texts); B = {q: [d for d, _ in bm.search(s.claims[q], 100)] for q in ALL}; L = json.load(open(f'{O}/lists.json')); assert all(B[q][:3] == L['bm25'][q] for q in ALL)
sc = {}
for f in (W.path('rerank', 'qwen3-rr.json'), W.path('..', 'l8', 'new_large.json'), f'{O}/rerank_new.json'):
    for q, d, x in json.load(open(f)): sc.setdefault(q, {})[d] = x
miss = [(q, d) for q in ALL for d in B[q] if d not in sc.get(q, {})]; print(len(miss), 'pairs to score', flush=True); p = f'{O}/rerank_new2.json'
if not os.path.exists(p):
    import rerank_qwen, torch; m = rerank_qwen.Reranker(); v = m.score([(s.claims[q], s.texts[d]) for q, d in miss], 'scifact'); assert len(v) == len(miss); json.dump([[q, d, float(x)] for (q, d), x in zip(miss, v)], open(p, 'w')); del m; gc.collect(); torch.cuda.empty_cache()
new = json.load(open(p)); assert [(q, d) for q, d, _ in new] == miss
for q, d, x in new: sc.setdefault(q, {})[d] = x
R = {q: sorted(B[q], key=lambda d: -sc[q][d]) for q in ALL}; json.dump(R, open(f'{O}/lists2.json', 'w'))
w = W.Wren(); torch = w.torch; torch.set_num_threads(4)
def ask(name, jobs, new_tokens=700, per=24):
    out = {}; t = time.time()
    for a in range(0, len(jobs), per):
        b = jobs[a:a + per]; x = w.tok([w.tok.apply_chat_template([{'role': 'user', 'content': j[1]}], add_generation_prompt=True, tokenize=False) for j in b], return_tensors='pt', padding=True).to('cuda')
        with torch.no_grad(): y = w.m.generate(**x, max_new_tokens=new_tokens, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=w.tok.pad_token_id)
        for (q, _, ids), z, k in zip(b, y, x['attention_mask'].sum(1).tolist()):
            txt = w.tok.decode(z[x['input_ids'].shape[1]:], skip_special_tokens=True).strip(); out[q] = {'answer': txt, 'ids': ids, 'read': k, 'written': len(w.tok(txt)['input_ids'])}
        json.dump(out, open(f'{O}/{name}.json', 'w'), ensure_ascii=False)
    print(name, len(out), 'answers', round(time.time() - t), 's', flush=True); assert len(out) == len(jobs)
F = lambda q, ids: C.new(s.claims[q], C.passages(ids), wording='F')
ask('words_form', [(q, F(q, B[q][:3]), B[q][:3]) for q in ALL])
ask('words_rr_form', [(q, F(q, R[q][:3]), R[q][:3]) for q in ALL])
g = [d for d in C.gold('48') if d == B['48'][0]][0]; e = [d for d in L['end']['48'][:3] if d != g]
ask('claim48', [(n, F('48', i), i) for n, i in (('study first, then the last set-up\'s first two', [g, *e[:2]]), ('study alone', [g]))], per=1)

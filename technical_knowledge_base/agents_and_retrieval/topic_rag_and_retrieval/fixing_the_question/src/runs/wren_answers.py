"""wren's verdicts on the 300 from the first three of the merged search after each repair; the world's prompt, order and batches. GPU. Writes <BIG>/wren.json"""
from common import *
if __name__ == '__main__':
    import torch; torch.set_num_threads(4); s, S = sets(); R = json.load(open(BIG + '/runs_scifact.json'))['merged']; w = W.Wren(); out = {}
    for k in ('claim', 'hyde + claim', 'wordings', 'rewrite'):
        ps = [W.prompt(s.claims[q], [(s.docs[d]['title'], s.docs[d]['text']) for d in R[k][q][:3]], 3) for q in s.test]; a = w.answer(ps, log=False); out[k] = {q: {'ids': R[k][q][:3], **x} for q, x in zip(s.test, a)}; print(k, sum(W.verdict(out[k][q]['answer']) == s.label(q) for q in s.answerable), flush=True); torch.cuda.empty_cache(); json.dump(out, open(BIG + '/wren.json', 'w'), ensure_ascii=False)

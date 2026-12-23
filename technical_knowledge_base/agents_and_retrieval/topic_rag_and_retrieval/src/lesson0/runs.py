"""Lesson 0's own runs on wren: the made-up handbook (invented.py) and the program shown on the page (tiny_rag.py's prompt is checked against it). GPU, about 2 minutes, card 1 under the lock gpu1:
  OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=1 nice -n 15 python -B runs.py
Writes out/invented.json: every prompt's passages and wren's answer, word for word. count.py counts them."""
import json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import torch, ragw as W, invented as I
torch.set_num_threads(4); w = W.Wren(); out = {'model': W.GENERATOR, 'claims': [], 'questions': []}
def forced(p):
    q = p.replace('"Supported", "Contradicted" or "Unable to answer based on given passages"', '"Supported" or "Contradicted"').replace('"Supported", "Contradicted" or "Unable to answer"', '"Supported" or "Contradicted"'); assert q != p; return q
def top3(claim, version, without=None):
    lib = I.library(version, without); bm = W.BM25({n: t + ' ' + x for n, (t, x) in lib.items()}); ids = [n for n, _ in bm.search(claim, 3)]; assert len(ids) == 3, claim
    return ids, [lib[n] for n in ids]
jobs = {}
for how in ('memory', 'memory, forced', 'note', 'note, forced', 'note missing', 'note missing, forced', 'note changed'):
    rows = []
    for c in I.CLAIMS:
        if how.startswith('memory'): ids, ps = [], None
        else: ids, ps = top3(c[2], 1 if how == 'note changed' else 0, c[0] if 'missing' in how else None)
        p = W.prompt(c[2], ps, 3 if ps else None); rows.append((ids, forced(p) if 'forced' in how else p))
    jobs[how] = rows
ans = {how: w.answer([p for _, p in rows], batch=20, log=False) for how, rows in jobs.items()}
for i, c in enumerate(I.CLAIMS): out['claims'].append({'note': c[0], 'agrees with version': c[1], 'claim': c[2], 'answers': {h: {'ids': jobs[h][i][0], **ans[h][i]} for h in jobs}})
def ask(t, ps): return f'{t}\nAnswer in one sentence, from the following three passages:\n' + '\n\n'.join(f'passage {i}: {a}. {x}' for i, (a, x) in enumerate(ps, 1))
Q = {'memory': [([], t + '\nAnswer in one sentence.') for _, t in I.QUESTIONS], 'memory, may decline': [([], t + '\nAnswer in one sentence. If you do not know, say "I do not know".') for _, t in I.QUESTIONS]}
for how in ('note', 'note missing'): Q[how] = [(ids, ask(t, ps)) for (n, t) in I.QUESTIONS for ids, ps in [top3(t, 0, n if how == 'note missing' else None)]]
A = {h: w.answer([p for _, p in rows], batch=20, log=False) for h, rows in Q.items()}
out['questions'] = [{'note': n, 'question': t, 'the note says': I.library(0)[n][1], 'answers': {h: {'ids': Q[h][i][0], **A[h][i]} for h in Q}} for i, (n, t) in enumerate(I.QUESTIONS)]
out['example prompt'] = jobs['note'][0][1]
json.dump(out, open('out/invented.json', 'w'), indent=1, ensure_ascii=False); print('written', len(out['claims']), len(out['questions']))

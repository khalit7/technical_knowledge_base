"""Checks: the loop printed on the page gives the same weights as fit(), its loss equals sentence-transformers' own, and the printed part runs alone. CPU, 1 minute."""
import re, torch
from data import W, H, split
from loop import fit, train, embed, loss_of
torch.set_num_threads(4); s, clean, tr, held, why = split(); mk = {q: list(s.rel[q]) for q in tr}
a, b = W.encoder('minilm'), W.encoder('minilm'); la = train(a, s.claims, s.texts, mk, 3, batch=8, seed=1); lb = fit(b, s.claims, s.texts, mk, 3, batch=8, seed=1)
assert max(abs(x - y) for x, y in zip(la, lb)) < 1e-6 and all(torch.equal(p, q) for p, q in zip(a.parameters(), b.parameters())); print('train and fit: the same weights', la)
from sentence_transformers.losses import MultipleNegativesRankingLoss as L
m = W.encoder('minilm').eval(); q = tr[:40]; pick, used = [], set()
for x in q:
    if len(pick) < 8 and mk[x][0] not in used: pick.append(x); used.add(mk[x][0])
A, B = [s.claims[x] for x in pick], [s.texts[mk[x][0]] for x in pick]; tok = lambda t: dict(m.tokenizer(t, padding=True, truncation=True, max_length=256, return_tensors='pt'))
with torch.no_grad(): ours = loss_of(embed(m, A) @ embed(m, B).T, torch.zeros(8, 8, dtype=torch.bool)).item(); theirs = L(m)([tok(A), tok(B)], None).item()
print('loss, ours and sentence-transformers', ours, theirs); assert abs(ours - theirs) < 1e-5
code = open(f'{H}/loop.py').read().split('# --- shown on the page\n')[1].split('# --- end of what is shown')[0]; g = {}; exec(code, g); from sentence_transformers import SentenceTransformer
print('the printed part alone', g['train'](SentenceTransformer(W.snapshot(W.EMBEDDERS['minilm']['repo'], W.EMBEDDERS['minilm']['rev']), device='cpu'), s.claims, s.texts, mk, 2, batch=8))

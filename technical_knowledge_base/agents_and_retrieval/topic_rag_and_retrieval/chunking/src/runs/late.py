"""Late chunking: the same pieces, embedded by the same model, once each piece alone and once cut out of the whole paper after the network has read it.
Model: nomic-ai/modernbert-embed-base (averages its token vectors; reads 8,192 tokens). A paper longer than 8,000 tokens is read in stretches of 8,000 that start every 4,000; a piece is taken from the stretch in whose middle it stands best.
late.py: writes rank/mbert/<cutting>.json (alone) and <cutting>+late.json. example.py uses it for the page's one sentence."""
import time, torch
from chunks import *
REPO, REV = 'nomic-ai/modernbert-embed-base', 'd556a88e332558790b210f7bdbe87da2fa94a8d8'
def load_model():
    from transformers import AutoModel, AutoTokenizer
    p = W.snapshot(REPO, REV); dev = 'cuda' if torch.cuda.is_available() else 'cpu'; t = AutoTokenizer.from_pretrained(p); t.model_max_length = 10**9
    return t, AutoModel.from_pretrained(p, dtype=torch.float32, attn_implementation='sdpa').to(dev).eval(), dev
def alone(t, m, dev, texts, batch=64):
    """One vector for each text: the average of all its token vectors, brought to length 1."""
    out = [None] * len(texts); order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    for k in range(0, len(order), batch):
        j = order[k:k + batch]; x = t([texts[i] for i in j], return_tensors='pt', padding=True, truncation=True, max_length=8192).to(dev)
        with torch.no_grad(): h = m(**x).last_hidden_state
        w = x['attention_mask'][..., None].float(); v = torch.nn.functional.normalize((h * w).sum(1) / w.sum(1), dim=1).cpu().numpy()
        for i, y in zip(j, v): out[i] = y
    return np.array(out)
def token_span(starts, ends, c):
    """The first and the last + 1 token of the piece of text c = (start, end). This tokenizer puts the space before a word into the word's token,
    so a token can begin one place before the piece: the first token is the first one that ENDS after the piece's start (test_spans.py)."""
    i = bisect.bisect_right(ends, c[0]); return i, max(bisect.bisect_left(starts, c[1]), i + 1)
def late(t, m, dev, p, pieces):
    """One pass over the whole paper; then, for each piece, the average of the token vectors inside it."""
    pre = 'search_document: '; ids = t(pre, add_special_tokens=False)['input_ids']; e = t(p.text, add_special_tokens=False, return_offsets_mapping=True); n = len(e['input_ids']); vec = {}
    starts = [0] if n <= 8000 else list(range(0, n - 4000, 4000)); a, b = zip(*e['offset_mapping']); span = lambda c: token_span(a, b, c); best = {}
    for c in pieces: i, j = span(c); best.setdefault(min(starts, key=lambda s: abs((i + j) / 2 - s - 4000) + (1e6 if j > s + 8000 or i < s else 0)), []).append((c, i, j))
    for s, cs in best.items():
        x = torch.tensor([[t.cls_token_id] + ids + e['input_ids'][s:s + 8000] + [t.sep_token_id]], device=dev)
        with torch.no_grad(): h = m(input_ids=x, attention_mask=torch.ones_like(x)).last_hidden_state[0, 1 + len(ids):-1]
        for c, i, j in cs: vec[tuple(c)] = torch.nn.functional.normalize(h[i - s:j - s].mean(0), dim=0).cpu().numpy()
    return np.array([vec[tuple(c)] for c in pieces])
if __name__ == '__main__':
    P, Q, _, _ = load(); t, m, dev = load_model(); d = BIG + '/rank/mbert'; os.makedirs(d, exist_ok=True); QV = alone(t, m, dev, ['search_query: ' + q['question'] for q in Q])
    for name in ('own-200', 'windows-200', 'own-100', 'sentence'):
        C = {i: CUTS[name](p) for i, p in P.items()}
        for how in ('', '+late'):
            s = time.time(); X = {}
            if how: X = {i: late(t, m, dev, P[i], C[i]) for i in P}
            else:
                flat = [(i, c) for i in C for c in C[i]]; V = alone(t, m, dev, ['search_document: ' + P[i].text[c[0]:c[1]] for i, c in flat]); k = 0
                for i in C: X[i] = V[k:k + len(C[i])]; k += len(C[i])
            R, S = {}, {}; flat = [(i, c) for i in C for c in C[i]]; V = np.concatenate([X[i] for i in C]); A = {q['id']: [[flat[j][0], *flat[j][1]] for j in t] for q, t in zip(Q, np.argsort(-(QV @ V.T), axis=1, kind='stable')[:, :120])}
            for q, v in zip(Q, QV): z = X[q['paper']] @ v; o = np.argsort(-z, kind='stable'); R[q['id']] = [list(C[q['paper']][j]) for j in o]; S[q['id']] = [round(float(z[j]), 4) for j in o]
            json.dump(dict(rank=R, score=S, shared=A), open(f'{d}/{name}{how}.json', 'w')); print(name, how, round(time.time() - s), 's', flush=True)

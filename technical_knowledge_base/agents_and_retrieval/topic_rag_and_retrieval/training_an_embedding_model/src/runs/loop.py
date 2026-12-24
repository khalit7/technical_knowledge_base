"""The training loop of lesson 4. loop_shown (between the two marks) is what the page prints; everything else here is what the experiments add to it."""
# --- shown on the page
import random
import torch, torch.nn.functional as F
from sentence_transformers import SentenceTransformer

def embed(model, texts):                                    # texts -> one vector of length 1 each
    x = model.tokenizer(texts, padding=True, truncation=True, max_length=256, return_tensors="pt")
    return F.normalize(model(dict(x.to(model.device)))["sentence_embedding"], dim=1)

def loss_of(table, also_marked, t=0.05):                    # table: one row per claim, one column per passage
    table = (table / t).masked_fill(also_marked, float("-inf"))      # other right passages are no wrong answers
    return F.cross_entropy(table, torch.arange(len(table), device=table.device))   # row i: column i is right

def train(model, claims, passages, marked, steps, batch=32, lr=2e-5, seed=0):
    # claims, passages: {id: text};  marked: {claim id: list of its marked passages}
    rng, queue, log = random.Random(seed), [], []
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    model.eval()                                            # dropout off, so that every number can be checked
    for step in range(steps):
        if len(queue) < batch:                              # too few left for a batch: shuffle all
            queue = rng.sample(list(marked), len(marked))
        rows, queue = queue[:batch], queue[batch:]
        cols = [rng.choice(marked[c]) for c in rows]        # one marked passage for each claim
        also = torch.tensor([[j != i and p in marked[c] for j, p in enumerate(cols)] for i, c in enumerate(rows)])
        table = embed(model, [claims[c] for c in rows]) @ embed(model, [passages[p] for p in cols]).T
        loss = loss_of(table, also.to(table.device))
        opt.zero_grad(); loss.backward(); opt.step()
        log.append(loss.item())
    return log
# --- end of what is shown

def fit(model, claims, passages, marked, steps, batch=32, lr=2e-5, seed=0, t=0.05, extra=None, parts=1, dims=None, prefix='', at=(), hook=None):
    """train() with the experiments' switches; with none set it gives the same weights (test.py checks).
    extra: {claim id: [passage ids]}: one more column per claim, drawn from its list, wrong for every row unless it is marked for that row.
    parts: gradient accumulation: the batch is cut into so many parts, each with its own table, one update. dims: Matryoshka sizes. at, hook: call hook(step) after these updates."""
    rng, queue, log = random.Random(seed), [], []; rx = random.Random(1000 + seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr); model.eval()
    for step in range(steps):
        if len(queue) < batch: queue = rng.sample(list(marked), len(marked))
        rows, queue = queue[:batch], queue[batch:]; cols = [rng.choice(marked[c]) for c in rows]; more = [rx.choice(extra[c]) for c in rows] if extra else []
        opt.zero_grad(); total = 0.0; n = len(rows) // parts
        for k in range(parts):
            r, c = rows[k * n:(k + 1) * n], cols[k * n:(k + 1) * n] + more[k * n:(k + 1) * n]
            also = torch.tensor([[j != i and p in marked[q] for j, p in enumerate(c)] for i, q in enumerate(r)]).to(model.device)
            Q, D = embed(model, [prefix + claims[q] for q in r]), embed(model, [passages[p] for p in c])
            if dims: loss = sum(loss_of(F.normalize(Q[:, :m], dim=1) @ F.normalize(D[:, :m], dim=1).T, also, t) for m in dims) / len(dims)
            else: loss = loss_of(Q @ D.T, also, t)
            (loss / parts).backward(); total += loss.item() / parts
        opt.step(); log.append(total)
        if step + 1 in at: hook(step + 1)
    return log

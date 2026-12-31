"""Write a corpus with a trained sparrow: documents sampled from scratch (each starts after <|endoftext|>),
token by token from softmax(logits / temperature), no top-k or top-p, until the model writes <|endoftext|>
or 1,024 tokens (sparrow's context) are written. A key-value cache keeps each step to one token's work.
A batch of rows is sampled together; a row that has finished keeps running but its extra tokens are thrown away."""
import math, torch, torch.nn.functional as F
from common import *
from sparrow import Sparrow, SparrowConfig, rope


def load_model(run, device="cuda"):
    sd = torch.load(os.path.join(ROOT, "runs", run, "model.pt"), map_location=device)
    m = Sparrow(SparrowConfig(layers=10, width=640, heads=10)).to(device)
    m.load_state_dict({k: v.float() for k, v in sd.items()}); m.eval()
    return m


def step(m, tok, t, kc, vc):
    """One position for every row: tok (rows,) at position t; writes its keys and values into the caches."""
    c = m.c; rows, H, hd = tok.shape[0], c.heads, c.width // c.heads
    x = m.emb(tok)[:, None, :]
    cos, sin = m.cos[t:t + 1], m.sin[t:t + 1]
    for i, b in enumerate(m.blocks):
        q, k, v = b.qkv(b.n1(x)).view(rows, 1, 3, H, hd).permute(2, 0, 3, 1, 4)
        q, k = rope(q, cos, sin), rope(k, cos, sin)
        kc[i, :, :, t:t + 1] = k.to(kc.dtype); vc[i, :, :, t:t + 1] = v.to(vc.dtype)
        a = F.scaled_dot_product_attention(q.to(kc.dtype), kc[i, :, :, :t + 1], vc[i, :, :, :t + 1])
        x = x + b.out(a.transpose(1, 2).reshape(rows, 1, c.width))
        g, u = b.up(b.n2(x)).chunk(2, -1)
        x = x + b.down(F.silu(g) * u)
    return (m.norm(x) @ m.emb.weight.T)[:, 0]


@torch.no_grad()
def batch_docs(m, rows, temp, gen, maxlen=1024):
    c = m.c; L, H, hd, dev = c.layers, c.heads, c.width // c.heads, m.emb.weight.device
    kc = torch.empty(L, rows, H, maxlen, hd, device=dev, dtype=torch.bfloat16 if dev.type == "cuda" else torch.float32); vc = torch.empty_like(kc)
    tok = torch.full((rows,), EOT, device=dev, dtype=torch.long)
    out = torch.zeros(rows, maxlen, device=dev, dtype=torch.long)
    end = torch.full((rows,), maxlen, device=dev, dtype=torch.long)
    for t in range(maxlen):
        with torch.autocast(dev.type, torch.bfloat16, enabled=dev.type == "cuda"):
            logits = step(m, tok, t, kc, vc).float()
        nxt = torch.multinomial(torch.softmax(logits / temp, -1), 1, generator=gen)[:, 0]
        out[:, t] = nxt
        newly = (nxt == EOT) & (end == maxlen)
        end = torch.where(newly, torch.full_like(end, t), end)
        tok = nxt
        if t % 16 == 15 and bool((end < maxlen).all()): break
    out, end = out.cpu().numpy(), end.cpu().numpy()
    docs = []
    for r in range(rows):
        if end[r] == 0: continue                     # an empty document
        docs.append(np.concatenate([out[r, :end[r]], [EOT]]).astype(np.uint16))
    return docs


def write_corpus(run, name, n_tokens, temp, seed, rows=512, deadline=None, part_tokens=1_000_000):
    """Samples in parts of about part_tokens (tok/<name>.parts/NNN.npy, part k seeded seed*1000+k), so a corpus can be
    finished over several GPU holds; when the parts reach n_tokens, writes tok/<name>.bin/.idx and returns the summary.
    Returns None when the deadline (a time.time() value) stops it first."""
    pdir = tok(name, "parts"); os.makedirs(pdir, exist_ok=True)
    have = sorted(f for f in os.listdir(pdir) if f.endswith(".npy"))
    n = sum(int(np.load(os.path.join(pdir, f)).shape[0]) for f in have)
    m, t0 = None, time.time()
    while n < n_tokens:
        if deadline and time.time() > deadline: return None
        m = m or load_model(run)
        k = len(have); gen = torch.Generator(device="cuda").manual_seed(seed * 1000 + k)
        part, pn = [], 0
        while pn < part_tokens:
            ds = batch_docs(m, rows, temp, gen); part += ds; pn += sum(len(d) for d in ds)
        np.save(os.path.join(pdir, f"{k:03d}.npy"), np.concatenate(part)); n += pn
        have.append(f"{k:03d}.npy")
        open(os.path.join(pdir, "times.txt"), "a").write(f"{k} {pn} {time.time() - t0:.1f}\n"); t0 = time.time()
    docs, total = [], 0
    for f in have:
        arr = np.load(os.path.join(pdir, f)); ends = np.flatnonzero(arr == EOT); st = 0
        for e in ends:
            docs.append(arr[st:e + 1]); total += e + 1 - st; st = e + 1
            if total >= n_tokens: break
        if total >= n_tokens: break
    write_docs(name, docs)
    secs = sum(float(l.split()[2]) for l in open(os.path.join(pdir, "times.txt")))
    toks = sum(int(l.split()[1]) for l in open(os.path.join(pdir, "times.txt")))
    return dict(name=name, model=run, temperature=temp, seed=seed, tokens=total, docs=len(docs), sample_seconds=round(secs), rate=toks / secs)


import time
if __name__ == "__main__":     # self-test on CPU: the cached step gives the same logits as a full forward
    torch.manual_seed(0)
    m = Sparrow(SparrowConfig(layers=2, width=128, heads=2, ctx=64)); m.eval()
    seq = torch.randint(1, 16384, (3, 20)); seq[:, 0] = EOT
    with torch.no_grad(): full = m(seq)
    c = m.c; H, hd = c.heads, c.width // c.heads
    kc = torch.zeros(c.layers, 3, H, 64, hd); vc = torch.zeros_like(kc)
    with torch.no_grad():
        for t in range(20):
            out = step(m, seq[:, t], t, kc, vc)
            assert torch.allclose(out, full[:, t], atol=1e-4), (t, (out - full[:, t]).abs().max())
    print("cached step matches full forward on 20 positions")

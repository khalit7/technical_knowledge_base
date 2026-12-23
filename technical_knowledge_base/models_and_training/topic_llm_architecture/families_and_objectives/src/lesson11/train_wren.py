"""train_wren.py: train wren (width 256, 6 blocks, 8 heads of 32) with one training objective, and judge it fairly.
Copied from lesson 2's src/lesson2/train_wren.py (the same loop, recipe and data order) and extended with the objectives:
  clm      next-token prediction, causal mask (lesson 2's "base")
  leak     next-token targets, but NO mask: every token reads every token (the mistake section 1 warns about)
  mlm      masked language modelling (BERT): 15% of positions chosen; 80% -> [MASK], 10% -> a random token, 10% unchanged;
           every token reads every token; loss only on the chosen positions
  prefix   prefix LM: a split point s drawn per text (uniform 1..255); tokens before s read each other both ways, the rest
           causally; loss only on the tokens after the split
  t5       span corruption with an encoder (3 blocks, both ways) and a decoder (3 blocks, causal, with cross-attention):
           15% of tokens in 13 spans of mean length 3, each span replaced by one sentinel; the decoder writes the spans
  mtp      next-token prediction plus a DeepSeek-V3-style multi-token module (depth 1): [norm(h_i); norm(Emb(t_i+1))] -> d,
           one block, the shared output layer, predicts t_i+2; loss = main + 0.3 * module
  clm_eq   clm trained on more tokens: as many training FLOPs as mtp (the factor is computed below)
  python train_wren.py <variant> <seed>   ->  out/runs/<variant>_s<seed>.json, weights in ~/kb_data/llm_architecture/l11/
Recipe (lesson 2's): AdamW 0.9/0.95, weight decay 0.1 on matrices, peak lr 3e-3, 300 warmup steps, cosine to 10%, clipping 1.0,
bf16 autocast, batches of 64 texts of 256 tokens (257 read), 50 million tokens, data order from the seed.
Run with  sh ../../../src/lesson0/gpu1.sh arch-l11 <venv>/bin/python train_wren.py clm 0"""
import json, math, os, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"); sys.path.insert(0, WORLD)
import common as C
from pretrain import lr_at, param_groups
import tiny_gpt
from tiny_gpt import GPT, GPTConfig, Block, make_norm

MASK_ID, SENT0 = 4100, 4101            # spare rows of the 4,160-row table (4,099 to 4,159 are never in the text)
NOISE, MEAN_SPAN = 0.15, 3.0
BIG = os.path.expanduser("~/kb_data/llm_architecture/l11")
D = 256; T = C.CTX; V = C.VOCAB

# ---------------------------------------------------------------------------------------- attention with any mask
# One global says what every self-attention layer may read: None = causal (the fast path), else a bool (B,1,T,T), True = may read.
MODE = {"mask": None}
def attn_forward(self, x, pos, cache=None, record=False):
    B, T_, _ = x.shape; Hh, hd = self.H, self.hd
    q = self.q(x).view(B, T_, Hh, hd).transpose(1, 2); k = self.k(x).view(B, T_, Hh, hd).transpose(1, 2); v = self.v(x).view(B, T_, Hh, hd).transpose(1, 2)
    m = MODE["mask"]
    y = F.scaled_dot_product_attention(q, k, v, is_causal=m is None, attn_mask=m, scale=self.scale)
    return self.o(y.transpose(1, 2).reshape(B, T_, Hh * hd)), None
tiny_gpt.Attention.forward = attn_forward

def causal(T_, dev): return torch.ones(T_, T_, dtype=torch.bool, device=dev).tril()
def full(B, T_, dev): return torch.ones(B, 1, T_, T_, dtype=torch.bool, device=dev)
def prefix_mask(s, T_, dev):            # s: (B,) split points; key j readable by query i if j <= i or j < s
    i = torch.arange(T_, device=dev)
    return ((i[None, :, None] >= i[None, None, :]) | (i[None, None, :] < s[:, None, None]))[:, None]

def stream(m, idx, mask=None):
    """The model's residual stream after every block (list of 7: before block 1, after each), and the final normed vector."""
    MODE["mask"] = mask; x, pos = m.embed(idx); hs = [x]
    for b in m.blocks:
        x = b(x, pos)[0]; hs.append(x)
    MODE["mask"] = None
    return hs, m.ln_f(x)

# ---------------------------------------------------------------------------------------- encoder-decoder
class Cross(nn.Module):
    """Cross-attention: queries from the decoder's tokens, keys and values from the encoder's output; no mask."""
    def __init__(s, d, h):
        super().__init__(); s.h, s.hd = h, d // h
        s.q, s.k, s.v, s.o = (nn.Linear(d, d, bias=False) for _ in range(4)); s.o.is_residual_out = True
    def forward(s, x, enc):
        B, Tq, _ = x.shape; Tk = enc.shape[1]
        q = s.q(x).view(B, Tq, s.h, s.hd).transpose(1, 2); k = s.k(enc).view(B, Tk, s.h, s.hd).transpose(1, 2); v = s.v(enc).view(B, Tk, s.h, s.hd).transpose(1, 2)
        return s.o(F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(B, Tq, -1))

class EncDec(nn.Module):
    def __init__(s, cfg, n_enc=3, n_dec=3, dec_len=64):
        super().__init__()
        s.wte = nn.Embedding(V, D); s.epos = nn.Embedding(T, D); s.dpos = nn.Embedding(dec_len, D)
        s.enc = nn.ModuleList(Block(cfg, i) for i in range(n_enc)); s.dec = nn.ModuleList(Block(cfg, i) for i in range(n_dec))
        s.cross = nn.ModuleList(Cross(D, cfg.n_head) for _ in range(n_dec)); s.cn = nn.ModuleList(make_norm(cfg) for _ in range(n_dec))
        s.enc_norm, s.ln_f = make_norm(cfg), make_norm(cfg)
        s.lm_head = nn.Linear(D, V, bias=False)
        s.apply(lambda mod: GPT._init(type("o", (), {"cfg": cfg})(), mod)); s.lm_head.weight = s.wte.weight
    def encode(s, src):
        B, Ts = src.shape; pos = torch.arange(Ts, device=src.device); x = s.wte(src) + s.epos(pos)
        MODE["mask"] = full(B, Ts, src.device)
        for b in s.enc: x = b(x, pos)[0]
        MODE["mask"] = None
        return s.enc_norm(x)
    def decode(s, enc, tgt_in):
        B, Td = tgt_in.shape; pos = torch.arange(Td, device=tgt_in.device); x = s.wte(tgt_in) + s.dpos(pos)
        for b, c, n in zip(s.dec, s.cross, s.cn):          # self-attention (causal), then cross-attention, then the feed-forward layer
            a, _ = b.mix(b.n1(x), pos); x = x + a
            x = x + c(n(x), enc)
            x = x + b.ffn(b.n2(x))
        return s.lm_head(s.ln_f(x))

def random_spans(n, rng):
    """T5's random_spans_noise_mask: n tokens, round(0.15 n) noise tokens in round(noise / 3) spans, alternating with clean spans,
    starting with a clean one. Returns a bool array, True = hidden."""
    nn_ = int(round(n * NOISE)); ns = max(1, int(round(nn_ / MEAN_SPAN))); nc = n - nn_
    def seg(total, k):                                     # cut `total` items into k non-empty pieces at random
        cuts = np.sort(rng.choice(np.arange(1, total), k - 1, replace=False)); return np.diff(np.concatenate([[0], cuts, [total]]))
    noise_l, clean_l = seg(nn_, ns), seg(nc, ns); out = []
    for c, z in zip(clean_l, noise_l): out += [False] * c + [True] * z
    return np.array(out)

def t5_example(toks, hidden):
    """Encoder input: the text with each hidden span replaced by one sentinel. Decoder target: sentinel, span, sentinel, span, ..., last sentinel."""
    src, tgt, k, prev = [], [], 0, False
    for t, h in zip(toks, hidden):
        if h:
            if not prev: src.append(SENT0 + k); tgt.append(SENT0 + k); k += 1
            tgt.append(int(t))
        else: src.append(int(t))
        prev = h
    tgt.append(SENT0 + k)
    return src, tgt

# ---------------------------------------------------------------------------------------- multi-token prediction module
class MTP(nn.Module):
    def __init__(s, cfg):
        super().__init__(); s.nh, s.ne = make_norm(cfg), make_norm(cfg); s.proj = nn.Linear(2 * D, D, bias=False)
        c7 = GPTConfig(vocab_size=V, ctx=T, d_model=D, n_layer=cfg.n_layer + 1, n_head=cfg.n_head)   # the module's block is the 7th
        s.block = Block(c7, cfg.n_layer); s.norm = make_norm(cfg)
        s.apply(lambda mod: GPT._init(type("o", (), {"cfg": cfg})(), mod))
    def forward(s, m, h_last, next_ids):               # h_last: main stream after the last block (B,T,D); next_ids: t_{i+1} (B,T)
        z = s.proj(torch.cat([s.nh(h_last), s.ne(m.wte(next_ids))], -1)); pos = torch.arange(z.shape[1], device=z.device)
        z = s.block(z, pos)[0]
        return m.lm_head(s.norm(z))

# ---------------------------------------------------------------------------------------- FLOPs (forward, per token), for clm_eq
def flops_per_token(extra_mtp=False):
    blk = 12 * D * D; head = D * V; att = 2 * 2 * (T / 2) * D          # matmul weights per block; output layer; scores and averaging, causal mean
    f = 2 * (6 * blk + head) + 6 * att
    if extra_mtp: f += 2 * (blk + 2 * D * D + head) + att
    return f
MTP_FACTOR = flops_per_token(True) / flops_per_token(False)

# ---------------------------------------------------------------------------------------- training
def main():
    variant, seed = sys.argv[1], int(sys.argv[2]); mult = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0   # optional: times 50M tokens
    lr_over = float(sys.argv[4]) if len(sys.argv) > 4 else None                                                  # optional: another peak learning rate
    tag = (variant if mult == 1 else f"{variant}_x{mult:g}") + (f"_lr{lr_over:g}" if lr_over else "")
    tokens = 50e6 * mult * (MTP_FACTOR if variant == "clm_eq" else 1)
    os.makedirs(BIG, exist_ok=True); os.makedirs(os.path.join(H, "out/runs"), exist_ok=True)
    C.set_deterministic(); dev = "cuda"; torch.manual_seed(seed)
    cfg = GPTConfig(vocab_size=V, ctx=T, **C.LADDER["wren"])
    if variant == "t5": m = EncDec(cfg).to(dev); extra = None
    else:
        m = GPT(cfg).to(dev); extra = MTP(cfg).to(dev) if variant == "mtp" else None
    params = list(m.parameters()) + (list(extra.parameters()) if extra else [])
    n_params = sum(p.numel() for p in {id(p): p for p in params}.values())
    tr = C.load_bin("train"); n_win = (len(tr) - 1) // T; perm = np.random.default_rng(seed).permutation(n_win)
    rng = np.random.default_rng(1000 + seed); B = 64; steps = int(tokens // (B * T)); peak = lr_over or 3e-3
    groups = param_groups(m, 0.1)
    if extra: groups[0]["params"] += [p for p in extra.parameters() if p.dim() >= 2]; groups[1]["params"] += [p for p in extra.parameters() if p.dim() < 2]
    opt = torch.optim.AdamW(groups, lr=peak, betas=(0.9, 0.95), eps=1e-8, fused=True)
    t0 = time.time(); rows = []; targets_seen = 0
    for s in range(steps):
        for g in opt.param_groups: g["lr"] = lr_at(s, steps, peak, 300, "cosine")
        ix = perm[s * B:(s + 1) * B]
        win = np.stack([tr[i * T:i * T + T + 1].astype(np.int64) for i in ix])
        xy = torch.from_numpy(win).to(dev, non_blocking=True)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            if variant in ("clm", "clm_eq", "leak", "mtp"):
                hs, h = stream(m, xy[:, :-1], None if variant != "leak" else full(B, T, dev))
                logits = m.lm_head(h); loss = F.cross_entropy(logits.float().reshape(-1, V), xy[:, 1:].reshape(-1)); n_t = B * T
                if variant == "mtp":
                    lm2 = extra(m, hs[-1][:, :-1], xy[:, 1:-1])                      # at position i, told t_{i+1}, predict t_{i+2}
                    l2 = F.cross_entropy(lm2.float().reshape(-1, V), xy[:, 2:].reshape(-1)); loss = loss + 0.3 * l2; n_t += B * (T - 1)
            elif variant == "prefix":
                sp = torch.from_numpy(rng.integers(1, T, B)).to(dev)
                _, h = stream(m, xy[:, :-1], prefix_mask(sp, T, dev)); logits = m.lm_head(h)
                keep = torch.arange(T, device=dev)[None] >= (sp[:, None] - 1)        # position i predicts token i+1; score the tokens from s on
                ce = F.cross_entropy(logits.float().reshape(-1, V), xy[:, 1:].reshape(-1), reduction="none").view(B, T)
                loss = (ce * keep).sum() / keep.sum(); n_t = int(keep.sum())
            elif variant == "mlm":
                x = xy[:, :-1].clone(); sel = torch.from_numpy(rng.random((B, T)) < 0.15).to(dev); r = torch.from_numpy(rng.random((B, T))).to(dev)
                x[sel & (r < 0.8)] = MASK_ID; rnd = sel & (r >= 0.8) & (r < 0.9)
                x[rnd] = torch.from_numpy(rng.integers(1, C.BASE_VOCAB, (B, T))).to(dev)[rnd]
                _, h = stream(m, x, full(B, T, dev)); logits = m.lm_head(h)
                loss = F.cross_entropy(logits.float()[sel], xy[:, :-1][sel]); n_t = int(sel.sum())
            elif variant == "t5":
                src, tgt = zip(*(t5_example(w[:T], random_spans(T, rng)) for w in win))
                src = torch.tensor(src, device=dev); tgt = torch.tensor(tgt, device=dev)
                tin = torch.cat([torch.full((B, 1), C.EOT, device=dev), tgt[:, :-1]], 1)
                logits = m.decode(m.encode(src), tin); loss = F.cross_entropy(logits.float().reshape(-1, V), tgt.reshape(-1)); n_t = tgt.numel()
        loss.backward(); torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        targets_seen += n_t
        if (s + 1) % 250 == 0 or s == steps - 1: rows.append([s + 1, round(loss.item(), 4)])
    torch.cuda.synchronize(); wall = time.time() - t0
    out = dict(variant=tag, seed=seed, token_multiple=mult, params=n_params, steps=steps, tokens=steps * B * T, targets=targets_seen,
               targets_per_text=round(targets_seen / (steps * B), 2), train_s=round(wall, 1), rows=rows, mtp_factor=round(MTP_FACTOR, 4),
               torch=torch.__version__, gpu=torch.cuda.get_device_name())
    sd = {"model": m.state_dict(), "extra": extra.state_dict() if extra else None}
    torch.save(sd, os.path.join(BIG, f"{tag}_s{seed}.pt"))
    if variant != "t5" and variant != "mlm":
        out["heldout_all"] = round(C.heldout_loss(m), 4)           # all of TinyStories validation, causal, the course's number
    json.dump(out, open(os.path.join(H, f"out/runs/{tag}_s{seed}.json"), "w"), indent=1)
    print(tag, seed, "params", n_params, "steps", steps, "targets/text", out["targets_per_text"], "heldout", out.get("heldout_all"), "s", out["train_s"], flush=True)

if __name__ == "__main__":
    main()

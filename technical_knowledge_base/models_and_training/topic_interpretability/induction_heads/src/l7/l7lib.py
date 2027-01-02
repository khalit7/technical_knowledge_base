"""l7lib.py: the measurements of lesson 7 (induction heads), shared by the run scripts in this folder.

Models: magpie (6 blocks) and magpie-attn2 (2 blocks, attention only), loaded from the world's checkpoints
($IT_WORLD/magpie/runs/<run>/ckpt_<step>.pt) with the world's model.py; the wired model from the world's wired.py.
Head names in data files follow TransformerLens ("l.h", both from 0); the page counts both from 1.

Inputs (all fixed by seeds, so every script and every checkpoint sees the same tokens):
  bare(n, L, seed)    <|endoftext|> + L random tokens (ids 300..8191, as in magpie's training codes) + the same L again.
  framed(n, L, seed)  <|endoftext|> + "Here is a code:" + L random tokens + ". Again:" + the same L (magpie's training frame).
  stories(n, L)       TinyStories validation: <|endoftext|> + the first L tokens of each story that has at least L tokens.
Scores (per head):
  previous-token score  mean attention from each token to the token just before it, on stories(200, 128) (Olsson et al.).
  prefix-matching score mean attention from each token of the second copy (its 2nd to last) to the token that followed
                        its first occurrence (Olsson et al.; the world's summarize.py uses the same on bare(16, 40)).
  copying score         share of tokens that the head, reading only that token's position, pushes into the top 10 of the
                        8,192 next-token logits along the direct path (its output through the final LayerNorm, scale
                        frozen, and the unembedding). 10 sequences of 25 random tokens. Chance 0.001. Our version of Olsson
                        et al.'s copying evaluator (theirs: share of the raised logits on the attended token, -1..1).
Losses: loss (nats) on the 2nd to last token of each copy, each predicted from the token before it."""
import json, math, os, sys
import numpy as np, torch, torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "magpie")); sys.path.insert(0, WORLD)
from model import load as _load                     # noqa: E402  (the world's magpie)
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
BIG = os.path.expanduser("~/kb_data/interp/l7")
torch.set_num_threads(int(os.environ.get("L7_THREADS", "8")))

def ckpt(run, step): return os.path.join(IT, "magpie", "runs", run, f"ckpt_{step}.pt")
def load(run, step, dev="cpu"):
    m = _load(ckpt(run, step), dev).float(); return m
def steps_of(run):
    """The checkpoints kept on disk (magpie's were pruned after step 2,000 to every 1,000; magpie-attn2 keeps every 250)."""
    import glob
    return sorted(int(f.split("_")[-1][:-3]) for f in glob.glob(os.path.join(IT, "magpie", "runs", run, "ckpt_*.pt")))

_TOK = None
def tok():
    global _TOK
    if _TOK is None:
        from tokenizers import Tokenizer
        _TOK = Tokenizer.from_file(os.path.join(WORLD, "magpie", "tokenizer.json"))
    return _TOK

def bare(n=100, L=40, seed=7):
    g = torch.Generator().manual_seed(seed); r = torch.randint(300, 8192, (n, L), generator=g)
    return dict(x=torch.cat([torch.zeros(n, 1, dtype=torch.long), r, r], 1), s1=1, s2=1 + L, L=L)

def framed(n=100, L=30, seed=7):
    pre, mid = tok().encode("Here is a code:").ids, tok().encode(". Again:").ids
    g = torch.Generator().manual_seed(seed); r = torch.randint(300, 8192, (n, L), generator=g)
    P, M = torch.tensor(pre).expand(n, -1), torch.tensor(mid).expand(n, -1)
    x = torch.cat([torch.zeros(n, 1, dtype=torch.long), P, r, M, r], 1)
    s1 = 1 + len(pre); return dict(x=x, s1=s1, s2=s1 + L + len(mid), L=L)

def stories(n=200, L=128):
    d = os.path.join(IT, "magpie", "data"); v = np.fromfile(os.path.join(d, "ts_val.bin"), dtype=np.uint16)
    o = np.load(os.path.join(d, "ts_val_off.npy")); ln = np.diff(np.append(o, len(v))) - 1   # tokens before the story's end mark
    idx = np.where(ln >= L)[0][:n]; assert len(idx) == n, (len(idx), n)
    rows = np.stack([v[o[i]: o[i] + L] for i in idx]).astype(np.int64)
    return torch.cat([torch.zeros(n, 1, dtype=torch.long), torch.from_numpy(rows)], 1)

def ts_rows(n=3000, L=256, seed=3):
    """TinyStories validation at random places: n rows of L consecutive tokens starting at random offsets of the stream
    (stories packed one after another, as in training), so token 20 and token 200 of a row sit at the same kinds of
    places in stories and differ only in how much text comes before them. The in-context learning score's input."""
    v = np.fromfile(os.path.join(IT, "magpie", "data", "ts_val.bin"), dtype=np.uint16)
    o = np.random.default_rng(seed).integers(0, len(v) - L, n)
    return torch.from_numpy(np.stack([v[i: i + L] for i in o]).astype(np.int64))

def copy_positions(seq):
    """(query, key) positions for prefix matching and (position, target) for the copy losses."""
    s1, s2, L = seq["s1"], seq["s2"], seq["L"]
    q = torch.arange(s2 + 1, s2 + L); k = q - s2 + s1 + 1       # r[j] in copy 2 -> the token after r[j] in copy 1
    return q, k

def copy_losses(logits, seq):
    """Mean loss on tokens 2..L of each copy (predicted from the token before), per sequence: (first, second)."""
    x, s1, s2, L = seq["x"], seq["s1"], seq["s2"], seq["L"]
    lp = logits.float().log_softmax(-1)
    def part(s):
        pos = torch.arange(s, s + L - 1); return -lp[:, pos].gather(-1, x[:, pos + 1, None])[..., 0].mean(1)
    return part(s1), part(s2)

def pattern_names(m): return [f"blocks.{i}.attn.hook_pattern" for i in range(m.cfg.n_layers)]

@torch.no_grad()
def prefix_scores(m, seq, cache=None):
    if cache is None: _, cache = m.run_with_cache(seq["x"], names_filter=lambda k: k.endswith("hook_pattern"))
    q, k = copy_positions(seq)
    return torch.stack([cache[nm][:, :, q, k].mean((0, 2)) for nm in pattern_names(m)])       # [layers, heads]

@torch.no_grad()
def prev_scores(m, rows):
    _, c = m.run_with_cache(rows, names_filter=lambda k: k.endswith("hook_pattern"))
    i = torch.arange(1, rows.shape[1])
    return torch.stack([c[nm][:, :, i, i - 1].mean((0, 2)) for nm in pattern_names(m)])

@torch.no_grad()
def copying_scores(m, n=10, L=25, seed=11, top=10):
    """For every head: if it attended only to one position, holding token t, would its output push t itself into the top
    `top` of all 8,192 next-token logits? The head's output from that position (its value vector times W_O), centred and
    divided by the run's mean final-LayerNorm scale, times the final LayerNorm weight and the unembedding (the direct
    path). Score = share of the n x L positions for which it does. Chance is top / 8,192 (0.001)."""
    g = torch.Generator().manual_seed(seed); r = torch.randint(300, 8192, (n, L), generator=g)
    x = torch.cat([torch.zeros(n, 1, dtype=torch.long), r], 1).to(m.unembed.W_U.device); r = x[:, 1:]
    _, c = m.run_with_cache(x)
    sc = c["ln_final.hook_scale"][:, 1:].mean(1, keepdim=True)
    WU, w = m.unembed.W_U, m.ln_final.w
    out = torch.zeros(m.cfg.n_layers, m.cfg.n_heads)
    for l in range(m.cfg.n_layers):
        v, WO = c[f"blocks.{l}.attn.hook_v"], m.blocks[l].attn.W_O
        for h in range(m.cfg.n_heads):
            o = v[:, 1:, h] @ WO[h]; o = o - o.mean(-1, keepdim=True)
            d = ((o / sc) * w) @ WU                                        # [n, L, V]
            me = d.gather(-1, r[..., None])[..., 0]
            out[l, h] = ((d > me[..., None]).sum(-1) < top).float().mean().cpu()
    return out

def mean_ablate_hooks(m, x, heads):
    """Hooks replacing each (layer, head)'s z with its mean over the batch at each position (lesson 1's mean ablation)."""
    _, c = m.run_with_cache(x, names_filter=lambda k: k.endswith("hook_z"))
    hooks = []
    for l, h in heads:
        mu = c[f"blocks.{l}.attn.hook_z"][:, :, h].mean(0)
        def f(z, hook, h=h, mu=mu): z = z.clone(); z[:, :, h] = mu; return z
        hooks.append((f"blocks.{l}.attn.hook_z", f))
    return hooks

@torch.no_grad()
def run_ablated(m, seq, heads):
    hooks = mean_ablate_hooks(m, seq["x"], heads) if heads else []
    names = pattern_names(m); store = {}
    def keep(p, hook): store[hook.name] = p.detach(); return p
    lg = m.run_with_hooks(seq["x"], fwd_hooks=hooks + [(nm, keep) for nm in names])
    f, s = copy_losses(lg, seq)
    return dict(first=f.mean().item(), second=s.mean().item(), prefix=prefix_scores(m, seq, store))

@torch.no_grad()
def run_path(m, seq, src, block, path, targets=None):
    """K-composition test: remove the direct contribution of source heads src [(l, h), l < block] from ONE input path
    ('q', 'k' or 'v') of block `block`'s heads (all heads, or only `targets`), replacing it by its mean over the batch at
    each position; every other path sees the real vectors. Returns copy losses and prefix scores."""
    x = seq["x"]
    _, c = m.run_with_cache(x, names_filter=lambda k: k.endswith("hook_z") or k == f"blocks.{block}.hook_resid_pre")
    delta = 0
    for l, h in src:
        res = torch.einsum("bte,ed->btd", c[f"blocks.{l}.attn.hook_z"][:, :, h], m.blocks[l].attn.W_O[h])
        delta = delta + (res.mean(0, keepdim=True) - res)
    at = m.blocks[block].attn; W, b = dict(q=(at.W_Q, at.b_Q), k=(at.W_K, at.b_K), v=(at.W_V, at.b_V))[path]
    new = torch.einsum("btd,hde->bthe", m.blocks[block].ln1(c[f"blocks.{block}.hook_resid_pre"] + delta), W) + b
    def f(t, hook):
        t = t.clone(); hs = targets if targets is not None else range(t.shape[2]); t[:, :, list(hs)] = new[:, :, list(hs)]; return t
    store = {}
    def keep(p, hook): store[hook.name] = p.detach(); return p
    lg = m.run_with_hooks(x, fwd_hooks=[(f"blocks.{block}.attn.hook_{path}", f)] + [(nm, keep) for nm in pattern_names(m)])
    fl, sl = copy_losses(lg, seq)
    return dict(first=fl.mean().item(), second=sl.mean().item(), prefix=prefix_scores(m, seq, store))

@torch.no_grad()
def icl(m, rows, early=20, late=200, bs=250):
    """Olsson et al.'s in-context learning score, scaled to magpie's context: loss on token `late` minus loss on token
    `early` (token k = the k-th token of the row), averaged over rows (ts_rows); also the mean loss at every position."""
    tot = torch.zeros(rows.shape[1] - 1); n = 0
    for i in range(0, rows.shape[0], bs):
        x = rows[i: i + bs]; lg = m(x)
        l = F.cross_entropy(lg[:, :-1].float().transpose(1, 2), x[:, 1:], reduction="none")
        tot += l.sum(0).cpu(); n += x.shape[0]
    per = tot / n                                                  # per[k-1] = loss on token k
    return dict(score=(per[late - 1] - per[early - 1]).item(), per_pos=per)

def hname(l, h): return f"{l + 1}.{h + 1}"                         # page numbering, both from 1

def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, "w"), indent=1)

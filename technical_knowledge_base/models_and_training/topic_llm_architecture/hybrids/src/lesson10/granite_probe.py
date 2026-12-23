"""granite_probe.py: what the few attention layers of a public hybrid do. IBM Granite-4.0-H-350M (base), 32 blocks: 28 Mamba-2 blocks and
4 attention blocks (0-based 10, 13, 17, 27), no position encoding, Apache 2.0, revision pinned below. Card 1 (runs.sh granite).
  copy     lesson 9's copying test on random tokens: L random token ids (1,000 to 49,999), then the same L again; loss and top-1
           accuracy on the second copy from its second token; 20 texts per L (text i of length L drawn with seed 10000 * L + i).
  heads    each attention head's copy score at L = 256: the share of the second copy's tokens (from its second) where the head's largest
           weight lands on the token to copy, and its mean weight there (the teacher-forced form of Wu et al.'s retrieval score).
  remove   every block's mixer switched off in turn (attention or Mamba-2 output set to 0; the feed-forward part kept): copy accuracy at
           L = 256 (10 texts) and loss on ordinary text (16 held-out children's stories joined to 512 tokens each, re-cut by Granite's
           tokenizer).
  headoff  the 12 heads with the highest copy score switched off (their 64 numbers set to 0 before the output table) against 12 random
           attention heads, 10 draws (never the best 12); and the same with 4.
  memory   from the config: the cache per token of the 4 attention blocks and the fixed state of the 28 Mamba-2 blocks.
-> out/granite_probe.json. Float32, eager attention (so the weights can be read), transformers' PyTorch path for Mamba-2."""
import json, os, sys, time
import numpy as np, torch
import torch.nn.functional as F
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig

H = os.path.dirname(os.path.abspath(__file__))
NAME, REV = "ibm-granite/granite-4.0-h-350m-base", "dc555b6939c863bb96034d1eae7601da36bd42e4"
COPY_L = [64, 256, 1024, 2048]; N_TEXT = 20; LO, HI = 1000, 50000; HEAD_L = 256; RM_L = 256; RM_N = 10


def copy_text(L, i):
    return np.random.default_rng(10000 * L + i).integers(LO, HI, L)


def stories(tok):
    sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
    import common as C
    va = np.asarray(C.load_bin("val")[:400000]); cut = np.flatnonzero(va == C.EOT).tolist() + [len(va)]
    S = [C.decode(va[a + 1:b].tolist()).strip() for a, b in zip(cut, cut[1:]) if b - a > 20]
    out, k = [], 0
    for i in range(16):
        ids = []
        while len(ids) < 512:
            ids += tok(S[k] + "\n\n").input_ids; k += 1
        out.append(ids[:512])
    return torch.tensor(out)


class Off:
    def __init__(self, m, block=None, heads=None):
        self.hs = []; L = m.model.layers
        if block is not None:
            lay = L[block]
            if lay.mamba is not None:
                self.hs.append(lay.mamba.register_forward_hook(lambda mod, i, o: torch.zeros_like(o)))
            else:
                self.hs.append(lay.self_attn.register_forward_hook(lambda mod, i, o: (torch.zeros_like(o[0]),) + tuple(o[1:])))
        for b, hl in (heads or {}).items():
            at = L[b].self_attn; hd = at.head_dim
            def pre(mod, args, hl=hl, hd=hd):
                y = args[0].clone()
                for h in hl: y[..., h * hd:(h + 1) * hd] = 0
                return (y,) + tuple(args[1:])
            self.hs.append(at.o_proj.register_forward_pre_hook(pre))
    def __enter__(self): return self
    def __exit__(self, *a):
        for h in self.hs: h.remove()


@torch.no_grad()
def copy(m, L, n=N_TEXT):
    sec, acc, first = [], [], []
    for i in range(n):
        t = copy_text(L, i); ids = torch.tensor(np.concatenate([t, t])[None], device="cuda")
        lp = F.log_softmax(m(ids).logits[0].float(), -1); tgt = ids[0, 1:]
        nll = -lp[:-1].gather(1, tgt[:, None])[:, 0]
        first.append(nll[:L - 1].mean().item()); sec.append(nll[L:].mean().item())
        acc.append((lp[L:-1].argmax(-1) == tgt[L:]).float().mean().item())
    return dict(L=L, first=round(float(np.mean(first)), 3), second=round(float(np.mean(sec)), 3), acc=round(float(np.mean(acc)), 3),
                acc_each=[round(a, 3) for a in acc])


@torch.no_grad()
def story_loss(m, S):
    tot, cnt = 0.0, 0
    for b in range(0, len(S), 4):
        x = S[b:b + 4].cuda(); lg = m(x).logits.float()
        tot += F.cross_entropy(lg[:, :-1].reshape(-1, lg.shape[-1]), x[:, 1:].reshape(-1), reduction="sum").item(); cnt += x[:, 1:].numel()
    return round(tot / cnt, 4)


@torch.no_grad()
def heads(m, attn_layers):
    W = {}
    hooks = [m.model.layers[b].self_attn.register_forward_hook(lambda mod, i, o, b=b: W.__setitem__(b, o[1].float())) for b in attn_layers]
    L = HEAD_L; q = torch.arange(L, 2 * L - 1, device="cuda"); k = q - L + 1                    # query at the second copy's token k-1 (0-based q)
    hit = {b: [] for b in attn_layers}; wt = {b: [] for b in attn_layers}
    for i in range(N_TEXT):
        t = copy_text(L, i); m(torch.tensor(np.concatenate([t, t])[None], device="cuda"))
        for b in attn_layers:
            w = W[b][0]                                                                         # (H, T, T)
            wq = w[:, q, :]; at = wq.gather(2, k.view(1, -1, 1).expand(w.shape[0], -1, 1))[..., 0]
            hit[b].append((wq.argmax(-1) == k.view(1, -1)).float().mean(1)); wt[b].append(at.mean(1))
    for h in hooks: h.remove()
    return {str(b): dict(score=[round(float(x), 3) for x in torch.stack(hit[b]).mean(0)], weight=[round(float(x), 3) for x in torch.stack(wt[b]).mean(0)]) for b in attn_layers}


def main(stage):
    """stage a: memory, story loss, copy, head scores; b: removing each block; c: switching heads off. Each a separate hold of card 1,
    merged into one JSON."""
    torch.manual_seed(0); cfg = AutoConfig.from_pretrained(NAME, revision=REV)
    tok = AutoTokenizer.from_pretrained(NAME, revision=REV)
    m = AutoModelForCausalLM.from_pretrained(NAME, revision=REV, dtype=torch.float32, attn_implementation="eager").cuda().eval()
    types = ["attention" if t in ("attention", "full_attention") else "mamba" for t in cfg.layer_types]   # transformers 5 names them full_attention / linear_attention
    attn = [i for i, t in enumerate(types) if t == "attention"]
    nh, nkv, hd = cfg.num_attention_heads, cfg.num_key_value_heads, cfg.hidden_size // cfg.num_attention_heads
    inner = cfg.mamba_expand * cfg.hidden_size; conv_dim = inner + 2 * cfg.mamba_n_groups * cfg.mamba_d_state
    state = cfg.mamba_n_heads * cfg.mamba_d_head * cfg.mamba_d_state; convs = conv_dim * (cfg.mamba_d_conv - 1)
    P = os.path.join(H, "out/granite_probe.json"); out = json.load(open(P)) if os.path.exists(P) else {}
    out.update(model=NAME, revision=REV, torch=torch.__version__, transformers=transformers.__version__,
               gpu=torch.cuda.get_device_name(), params=sum(p.numel() for p in m.parameters()), layer_types=types, attention_blocks=attn,
               memory=dict(kv_numbers_per_token=2 * len(attn) * nkv * hd, n_attention=len(attn), n_kv_heads=nkv, head_dim=hd,
                           mamba_state_numbers_per_block=state, mamba_conv_numbers_per_block=convs, n_mamba=types.count("mamba"),
                           ssm_state_size=cfg.mamba_d_state, mamba_heads=cfg.mamba_n_heads, mamba_head_dim=cfg.mamba_d_head))
    S = stories(tok); t0 = time.time()
    if stage == "a":
        out["date_a"] = time.strftime("%Y-%m-%d")
        out["story_loss"] = story_loss(m, S)
        out["copy"] = [copy(m, L) for L in COPY_L]; print("copy", [(c["L"], c["first"], c["second"], c["acc"]) for c in out["copy"]], flush=True)
        out["heads"] = heads(m, attn); print("heads", {b: max(v["score"]) for b, v in out["heads"].items()}, flush=True)
        out["remove_base"] = dict(acc=copy(m, RM_L, RM_N)["acc"], story_loss=out["story_loss"])
    if stage == "b":
        rm = []
        for b in range(len(types)):
            with Off(m, block=b):
                rm.append(dict(block=b, kind=types[b], acc=copy(m, RM_L, RM_N)["acc"], story_loss=story_loss(m, S)))
            print("remove", rm[-1], round(time.time() - t0), "s", flush=True)
        out["remove"] = rm
    if stage == "c":
        cand = sorted([(out["heads"][str(b)]["score"][h], b, h) for b in attn for h in range(nh)], reverse=True)
        rng = np.random.default_rng(1); out["headoff"] = {}
        for k in (4, 12):
            best = [(b, h) for _, b, h in cand[:k]]; rest = [(b, h) for _, b, h in cand[k:]]
            def run(hs):
                d = {}
                for b, h in hs: d.setdefault(b, []).append(h)
                with Off(m, heads=d):
                    return dict(heads=[[b, h] for b, h in hs], acc=copy(m, RM_L, RM_N)["acc"], story_loss=story_loss(m, S))
            out["headoff"][str(k)] = dict(best=run(best), random=[run([rest[j] for j in rng.choice(len(rest), k, replace=False)]) for _ in range(10)])
            print("headoff", k, out["headoff"][str(k)]["best"], [r["acc"] for r in out["headoff"][str(k)]["random"]], flush=True)
    out["seconds_" + stage] = round(time.time() - t0, 1)
    json.dump(out, open(P, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])

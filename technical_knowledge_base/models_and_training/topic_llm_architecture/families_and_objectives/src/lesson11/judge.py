"""judge.py: judge every trained wren of train_wren.py fairly, on the same held-out windows of TinyStories validation.
  python judge.py <variant> <seed>   ->  out/judge/<variant>_s<seed>.json
What is measured (each where it applies):
  second_half   next-token loss on tokens 128..256 of 2,048 held-out texts of 257 tokens, given everything before
                (clm, clm_eq, mtp's main output, leak under the causal mask; prefix with the first 128 tokens as its prefix)
  blank         one blank per text, at a position p drawn once (seeded) from 64..191 of 2,048 held-out texts of 256 tokens:
                loss and top-1 of the hidden token. mlm: [MASK] at p, both sides read. t5: a sentinel at p, the decoder's
                first word. clm and prefix: left side only (the next-token guess at p). clm also with both sides, by
                rescoring: its 32 likeliest words at p, each scored by the likelihood of the whole text with it in place
                (32 passes per blank, on the first 512 texts).
  as_writer     the next token when the text after it does not exist yet (positions 128..255 of 64 texts): mlm reads the
                text so far plus one [MASK] at the end; t5 reads the text so far plus a sentinel and writes its first word;
                clm reads the text so far (the same as second_half, on these 64 texts)
  mtp           the module's guess at t+2 (told the true t+1), its top-1, and how often it equals the main output's own
                greedy choice one step later (a draft that would be accepted)
  sentence      the likeliest next words after "The dog wanted the bone, so Tim threw the" for each model"""
import json, os, re, sys
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as W
C = W.C; T, V = W.T, W.V; dev = "cuda"
NW, NR, NWRITE = 2048, 512, 64

def load(variant, seed):
    cfg = W.GPTConfig(vocab_size=V, ctx=T, **C.LADDER["wren"])
    if variant == "random": torch.manual_seed(seed); return W.GPT(cfg).to(dev).eval(), None     # untrained: the probes' control
    sd = torch.load(os.path.join(W.BIG, f"{variant}_s{seed}.pt"), map_location="cpu", weights_only=True)
    m = W.EncDec(cfg) if variant.startswith("t5") else W.GPT(cfg)
    m.load_state_dict(sd["model"]); ex = None
    if sd.get("extra") is not None: ex = W.MTP(cfg); ex.load_state_dict(sd["extra"]); ex = ex.to(dev).eval()
    return m.to(dev).eval(), ex

def val_windows(n, L):
    va = C.load_bin("val"); return torch.from_numpy(np.stack([va[i * T:i * T + L].astype(np.int64) for i in range(n)]))

@torch.no_grad()
def logits_of(m, x, mask=None):
    with torch.autocast("cuda", dtype=torch.bfloat16):
        return m.lm_head(W.stream(m, x, mask)[1]).float()

@torch.no_grad()
def main():
    variant, seed = sys.argv[1], int(sys.argv[2]); base = re.split("_x|_lr", variant)[0]; C.set_deterministic(); torch.manual_seed(0)
    m, ex = load(variant, seed); out = dict(variant=variant, seed=seed)
    win = val_windows(NW, T + 1); rng = np.random.default_rng(11); P = rng.integers(64, 192, NW)
    clmlike = base in ("clm", "clm_eq", "mtp", "leak", "random")
    # ---- second half
    if clmlike or base == "prefix":
        tot = cnt = 0.0; tot_all = 0.0
        for b in range(0, NW, 128):
            xy = win[b:b + 128].to(dev); B = len(xy)
            mask = W.prefix_mask(torch.full((B,), 128, device=dev), T, dev) if base == "prefix" else None
            lg = logits_of(m, xy[:, :-1], mask); ce = F.cross_entropy(lg.reshape(-1, V), xy[:, 1:].reshape(-1), reduction="none").view(B, T)
            tot += ce[:, 127:].sum().item(); cnt += ce[:, 127:].numel(); tot_all += ce.sum().item()
        out["second_half"] = tot / cnt
        if clmlike: out["all_positions"] = tot_all / (NW * T)
    # ---- one blank per text
    toks = win[:, :T]; ans = toks[torch.arange(NW), torch.from_numpy(P)]
    lp_all, top_all = [], []
    for b in range(0, NW, 128):
        x = toks[b:b + 128].clone().to(dev); p = torch.from_numpy(P[b:b + 128]).to(dev); B = len(x); a = ans[b:b + 128].to(dev); ar = torch.arange(B, device=dev)
        if base == "mlm":
            x[ar, p] = W.MASK_ID; lg = logits_of(m, x, W.full(B, T, dev))[ar, p]
        elif base == "t5":
            src = torch.stack([torch.cat([x[i, :p[i]], torch.tensor([W.SENT0], device=dev), x[i, p[i] + 1:]]) for i in range(B)])
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lg = m.decode(m.encode(src), torch.tensor([[C.EOT, W.SENT0]] * B, device=dev)).float()[:, 1]
        elif base == "prefix":
            lg = logits_of(m, x, W.prefix_mask(p, T, dev))[ar, p - 1]
        else:
            lg = logits_of(m, x)[ar, p - 1]
        lp = lg.log_softmax(-1); lp_all.append(-lp[ar, a]); top_all.append(lp.argmax(-1) == a)
    out["blank_loss"] = torch.cat(lp_all).mean().item(); out["blank_top1"] = torch.cat(top_all).float().mean().item()
    # ---- t5 in its own format: the training's corruption (13 spans, 38 tokens) on 512 held-out texts; top-1 of each span's first token
    #      (teacher-forced, as in training). Added after the four-times runs: one sentinel in an otherwise whole text is not what it was trained on.
    if base == "t5":
        r2 = np.random.default_rng(5); hit = []
        for b in range(0, NR, 64):
            src, tgt = zip(*(W.t5_example(w.numpy(), W.random_spans(T, r2)) for w in toks[b:b + 64]))
            src = torch.tensor(src, device=dev); tgt = torch.tensor(tgt, device=dev); tin = torch.cat([torch.full((len(tgt), 1), C.EOT, device=dev), tgt[:, :-1]], 1)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                lg = m.decode(m.encode(src), tin).float()
            sent = tgt >= W.SENT0; first = torch.zeros_like(sent); first[:, 1:] = sent[:, :-1] & ~sent[:, 1:]
            hit.append((lg.argmax(-1) == tgt)[first])
        out["own_first_top1"] = torch.cat(hit).float().mean().item()
    # ---- clm with both sides, by rescoring 32 candidates
    if base == "clm":
        hits, nll, K = [], [], 32
        for i in range(NR):
            x = toks[i].to(dev); p = int(P[i])
            lg = logits_of(m, x[None])[0, p - 1].log_softmax(-1); cand = lg.topk(K).indices
            xs = x[None].repeat(K, 1); xs[:, p] = cand
            l2 = logits_of(m, xs).log_softmax(-1)                          # score of the whole text with each candidate
            tl = l2[:, :-1].gather(-1, xs[:, 1:, None])[..., 0]; score = tl[:, p - 1:].sum(-1)
            hits.append(bool(cand[score.argmax()] == x[p]))
            post = score.log_softmax(0); j = (cand == x[p]).nonzero()
            nll.append(float(-post[j[0, 0]]) if len(j) else float("nan"))
        out["blank_rescore_top1"] = float(np.mean(hits)); out["blank_rescore_in_top32"] = float(np.mean([not np.isnan(v) for v in nll]))
        out["blank_left_top1_first512"] = torch.cat(top_all)[:NR].float().mean().item()
    # ---- as a writer: the next token when the rest of the text does not exist
    if base in ("mlm", "t5", "clm"):
        nl, hit = [], []
        for i in range(NWRITE):
            x = win[i].to(dev); ps = list(range(128, 256))
            if base == "clm":
                lg = logits_of(m, x[None, :T])[0, 127:255]; tgt = x[128:256]
            elif base == "mlm":
                xs = torch.full((len(ps), T), C.EOT, device=dev); mk = torch.zeros(len(ps), 1, T, T, dtype=torch.bool, device=dev)
                for j, q in enumerate(ps):
                    xs[j, :q] = x[:q]; xs[j, q] = W.MASK_ID; mk[j, 0, :q + 1, :q + 1] = True; mk[j, 0, q + 1:, :] = True   # padding after: read nothing useful, never read
                lg = logits_of(m, xs, mk)[torch.arange(len(ps)), torch.tensor(ps)]; tgt = x[128:256]
            else:
                lgs = []
                for j, q in enumerate(ps):
                    src = torch.cat([x[:q], torch.tensor([W.SENT0], device=dev)])[None]
                    with torch.autocast("cuda", dtype=torch.bfloat16):
                        lgs.append(m.decode(m.encode(src), torch.tensor([[C.EOT, W.SENT0]], device=dev)).float()[0, 1])
                lg = torch.stack(lgs); tgt = x[128:256]
            lp = lg.log_softmax(-1); nl.append(-lp.gather(-1, tgt[:, None])[:, 0]); hit.append(lp.argmax(-1) == tgt)
        out["writer_loss"] = torch.cat(nl).mean().item(); out["writer_top1"] = torch.cat(hit).float().mean().item()
    # ---- the multi-token module as a draft
    if base == "mtp":
        acc2 = agree = top1 = n = 0
        for b in range(0, 512, 64):
            xy = win[b:b + 64].to(dev)
            with torch.autocast("cuda", dtype=torch.bfloat16):
                hs, h = W.stream(m, xy[:, :-1]); main = m.lm_head(h).float(); d2 = ex(m, hs[-1][:, :-1], xy[:, 1:-1]).float()
            g = main.argmax(-1); dr = d2.argmax(-1)                             # dr[:, i] guesses t_{i+2}; g[:, i+1] is the main guess for t_{i+2}
            acc2 += (dr == xy[:, 2:]).sum().item(); agree += (dr == g[:, 1:]).sum().item(); top1 += (g == xy[:, 1:]).sum().item(); n += dr.numel()
        out["mtp_t2_top1"] = acc2 / n; out["mtp_agree"] = agree / n; out["main_top1"] = top1 / (512 * T)
    # ---- the sentence
    s = "The dog wanted the bone, so Tim threw the"; ids = torch.tensor([[C.EOT] + C.encode(s)], device=dev); say = lambda i: C.decode([int(i)])
    if base == "mlm":
        x = torch.cat([ids, torch.tensor([[W.MASK_ID]], device=dev)], 1); lg = logits_of(m, x, W.full(1, x.shape[1], dev))[0, -1]
    elif base == "t5":
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m.decode(m.encode(torch.cat([ids, torch.tensor([[W.SENT0]], device=dev)], 1)), torch.tensor([[C.EOT, W.SENT0]], device=dev)).float()[0, 1]
    else:
        lg = logits_of(m, ids)[0, -1]
    p = lg.softmax(-1); t = p.topk(5); out["sentence"] = [[say(i), round(float(v), 4)] for v, i in zip(*t)]
    out["p_bone"] = round(float(p[C.encode(" bone")[0]]), 4); out["p_ball"] = round(float(p[C.encode(" ball")[0]]), 4)
    os.makedirs(os.path.join(H, "out/judge"), exist_ok=True)
    json.dump(out, open(os.path.join(H, f"out/judge/{variant}_s{seed}.json"), "w"), indent=1)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}), flush=True)

if __name__ == "__main__":
    main()

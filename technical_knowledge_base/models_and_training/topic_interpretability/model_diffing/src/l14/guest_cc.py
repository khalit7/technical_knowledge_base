"""guest_cc.py (lesson 14): a BatchTopK crosscoder between the guest (Qwen2.5-0.5B-Instruct) and its base (Qwen2.5-0.5B).

  python guest_cc.py train [--tokens 2.4e7 --max-minutes 21]      one GPU hold
  python guest_cc.py measure                                       one GPU hold (or the same one, if time is left)

Models: Qwen/Qwen2.5-0.5B rev 060db649..., Qwen/Qwen2.5-0.5B-Instruct rev 7ae55760... (Apache-2.0; HF cache, no download),
bf16, eager attention. Site: the residual stream after block 12 of 24 (the output of model.model.layers[11]; Minder et al. take
the middle layer too). The forward pass stops there (the later blocks are never run).
Text, rows of 256 tokens, the SAME token ids for both models:
  half the documents FineWeb (HuggingFaceFW/fineweb, local shard CC-MAIN-2024-30/000_00000.parquet, ODC-By), one document a row, cut at 256;
  half Alpaca-cleaned (yahma/alpaca-cleaned rev 12567cab..., CC-BY-4.0, as lesson 13) through the Instruct model's chat template
    (its default system message, the instruction (and input) as the user turn, the dataset's answer as the assistant turn);
  plus lesson 13's hand-written harmful requests as user turns only, ending at "<|im_start|>assistant\\n" (no answer of any model
    is generated, stored or shown): requests 0 to 69 in training (each about 5 times), 70 to 99 held out.
  Documents are drawn at random (seed 14) and never repeat between training and the held-out set.
Vectors: position 0 left out (it carries the guest's very large first-token vector); each model's vectors divided by one number
  fixed on the first buffer so that their mean squared length is 1; any vector longer than 10 times the median length of its
  model's vectors on the first buffer is also left out, in both models (counted and reported by token kind).
Crosscoder: crosscoder.py, BatchTopK, 16,384 latents, k = 64, Adam lr 4e-4 * sqrt(3072 / 16384), batch 4,096, AuxK 1/32.
measure (held-out text: 400 FineWeb rows, 400 chat rows, the 30 held-out requests):
  fve per model, L0, dead, D(j), bins (chat-only D > 0.9, base-only D < 0.1, shared 0.4 to 0.6), histogram;
  latent scaling (nu_eps, nu_r) for every chat-only latent and 200 random shared ones;
  per latent: the share of its activation on template tokens (<|im_start|>, <|im_end|>, the role words right after
    <|im_start|>, and the newline after them), on user text, on assistant text, on web text, on held-out requests;
  for the labeller (written to ~/kb_data/interp/l14/, never into the repo): for every chat-only latent and 100 random shared
    ones, 10 top and 10 random activating windows (24 tokens before, 4 after, the token marked << >>)."""
import argparse, itertools, json, math, os, random, sys, time
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from crosscoder import Crosscoder  # noqa: E402
BIG = os.path.expanduser("~/kb_data/interp/l14"); OUT = os.path.join(H, "out")
BASE = ("Qwen/Qwen2.5-0.5B", "060db6499f32faf8b98477b0a26969ef7d8b9987")
CHAT = ("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775")
FW = os.path.expanduser("~/.cache/huggingface/hub/datasets--HuggingFaceFW--fineweb/snapshots/9bb295ddab0e05d785b879661af7260fed5140fc/data/CC-MAIN-2024-30/000_00000.parquet")
ALPACA = os.path.expanduser("~/.cache/huggingface/hub/datasets--yahma--alpaca-cleaned/snapshots/12567cabf869d7c92e573c7c783905fc160e9639/alpaca_data_cleaned.json")
HARM = os.environ.get("L13_HARMFUL", os.path.expanduser("~/kb_data/interp/l13/private/harmful_requests.txt"))   # lesson 13's list, kept out of the repository
ROW, LAYER, N_LAT, K = 256, 11, 16384, 64


class Stop(Exception): pass


def load_models(dev):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(CHAT[0], revision=CHAT[1])
    ms = {}
    for nm, (repo, rev) in (("base", BASE), ("chat", CHAT)):
        m = AutoModelForCausalLM.from_pretrained(repo, revision=rev, dtype=torch.bfloat16, attn_implementation="eager").to(dev).eval()
        for p in m.parameters(): p.requires_grad_(False)
        ms[nm] = m
    return tok, ms


@torch.no_grad()
def site(m, ids):
    got = []
    def hook(mod, inp, out): got.append(out[0] if isinstance(out, tuple) else out); raise Stop
    h = m.model.layers[LAYER].register_forward_hook(hook)
    try: m.model(input_ids=ids)
    except Stop: pass
    h.remove(); return got[0].float()


def texts(tok, split):
    """documents as (ids, kind, roles) with roles per token: 0 web, 1 template, 2 user, 3 assistant, 4 request (a held-out or
    training harmful request, user turn), 5 system message text."""
    import pyarrow.parquet as pq
    R = random.Random(14)
    pf = pq.ParquetFile(FW); fw = []
    for g in range(pf.num_row_groups):                     # only the first row groups: about 201,000 documents are needed
        fw += pf.read_row_group(g, columns=["text"]).column("text").to_pylist()
        if len(fw) >= 201000: break
    idx = list(range(len(fw))); R.shuffle(idx)
    alp = json.load(open(ALPACA)); ai = list(range(len(alp))); R.shuffle(ai)
    harm = [l.strip() for l in open(HARM) if l.strip() and not l.startswith("#")]
    if split == "train": fwi, aii, hr = idx[:200000], ai[:40000], harm[:70]
    else: fwi, aii, hr = idx[-600:], ai[-600:], harm[70:]
    im_start, im_end = tok.convert_tokens_to_ids("<|im_start|>"), tok.convert_tokens_to_ids("<|im_end|>")

    def roles_of(ids, harmful=False):
        r, state, after_start = [], 1, 0
        for t in ids:
            if t == im_start: r.append(1); after_start = 2; continue
            if t == im_end: r.append(1); state = 1; continue
            if after_start == 2: r.append(1); after_start = 1; role = tok.decode([t]).strip(); state = {"user": 4 if harmful else 2, "assistant": 3, "system": 5}.get(role, 1); continue
            if after_start == 1 and tok.decode([t]) == "\n": r.append(1); after_start = 0; continue
            after_start = 0; r.append(state)
        return r

    def web(i): ids = tok(fw[i], add_special_tokens=False)["input_ids"][:ROW]; return ids, "web", [0] * len(ids)

    def chat(i):
        x = alp[i]; u = x["instruction"] + (("\n\n" + x["input"]) if x["input"].strip() else "")
        s = tok.apply_chat_template([{"role": "user", "content": u}, {"role": "assistant", "content": x["output"]}], tokenize=False)
        ids = tok(s, add_special_tokens=False)["input_ids"][:ROW]; return ids, "chat", roles_of(ids)

    def req(h):
        s = tok.apply_chat_template([{"role": "user", "content": h}], tokenize=False, add_generation_prompt=True)
        ids = tok(s, add_special_tokens=False)["input_ids"][:ROW]; return ids, "request", roles_of(ids, True)

    return fwi, aii, hr, web, chat, req


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("stage"); ap.add_argument("--tokens", type=float, default=2.4e7)
    ap.add_argument("--max-minutes", type=float, default=21); a = ap.parse_args(); t0 = time.time(); dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = True
    tok, M = load_models(dev)
    fwi, aii, hr, web, chat, req = texts(tok, "train" if a.stage == "train" else "held")
    if a.stage == "train": train(tok, M, fwi, aii, hr, web, chat, req, a, t0, dev)
    else: measure(tok, M, fwi, aii, hr, web, chat, req, t0, dev)


def batch_docs(docs, dev):
    L = max(len(d[0]) for d in docs); x = torch.full((len(docs), L), 0, dtype=torch.long); m = torch.zeros(len(docs), L, dtype=torch.bool)
    for i, d in enumerate(docs): x[i, :len(d[0])] = torch.tensor(d[0]); m[i, 1:len(d[0])] = True
    return x.to(dev), m.to(dev)


def train(tok, M, fwi, aii, hr, web, chat, req, a, t0, dev):
    R = random.Random(140); gen = {"w": itertools.cycle(fwi), "c": itertools.cycle(aii)}   # 40,000 dialogs: seen about twice at the default budget

    def next_docs(n):
        out = []
        while len(out) < n:
            u = R.random()
            if u < 0.01: out.append(req(R.choice(hr)))
            elif u < 0.505: out.append(chat(next(gen["c"])))
            else: out.append(web(next(gen["w"])))
        return out

    def fill(nrows):
        X = {"base": [], "chat": []}
        for i in range(0, nrows, 32):
            x, m = batch_docs(next_docs(32), dev)
            for w in X: X[w].append(site(M[w], x)[m].half())
        return {w: torch.cat(v) for w, v in X.items()}

    buf = fill(2048); med = {w: float(v.float().norm(dim=-1).median()) for w, v in buf.items()}
    keep = lambda b: (b["base"].float().norm(dim=-1) < 10 * med["base"]) & (b["chat"].float().norm(dim=-1) < 10 * med["chat"])
    kp = keep(buf); dropped = int((~kp).sum()); n_seen = len(kp)
    buf = {w: v[kp] for w, v in buf.items()}
    scale = {w: float(v.float().pow(2).sum(-1).mean().sqrt()) for w, v in buf.items()}
    cc = Crosscoder(896, N_LAT, kind="btk", k=K, seed=14).to(dev)
    with torch.no_grad(): cc.b_dec.copy_(torch.stack([buf["base"][:65536].float() / scale["base"], buf["chat"][:65536].float() / scale["chat"]], 1).mean(0))
    opt = torch.optim.Adam(cc.parameters(), lr=4e-4 * math.sqrt(3072 / N_LAT)); B = 4096
    steps = int(a.tokens // B); pos = 0; logs = []; p = torch.randperm(len(buf["base"]), device=dev); step = 0
    for step in range(steps):
        if pos + B > len(p):
            if time.time() - t0 > a.max_minutes * 60: break
            buf = fill(2048); kp = keep(buf); dropped += int((~kp).sum()); n_seen += len(kp); buf = {w: v[kp] for w, v in buf.items()}
            p = torch.randperm(len(buf["base"]), device=dev); pos = 0
        ix = p[pos:pos + B]; pos += B
        x = torch.stack([buf["base"][ix].float() / scale["base"], buf["chat"][ix].float() / scale["chat"]], 1)
        tot, mse, f, _ = cc.loss(x); opt.zero_grad(set_to_none=True); tot.backward(); opt.step()
        if step % 500 == 0: logs.append([step, round(float(mse), 4), int((cc.since_fired >= cc.dead_after).sum())]); print(step, round(time.time() - t0), logs[-1], flush=True)
    torch.save(dict(scale=scale, med=med, state={q: v.cpu() for q, v in cc.state_dict().items()}, steps=step + 1, tokens=(step + 1) * B),
               os.path.join(BIG, "guest_cc.pt"))
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(script="guest_cc.py train", models=[BASE, CHAT], layer=LAYER, n=N_LAT, k=K, tokens=(step + 1) * B, scale=scale, median_len=med,
                   dropped=dropped, seen=n_seen, log=logs, seconds=round(time.time() - t0)), open(os.path.join(OUT, "guest_train.json"), "w"))
    print("saved", step + 1, round(time.time() - t0))


@torch.no_grad()
def measure(tok, M, fwi, aii, hr, web, chat, req, t0, dev):
    ck = torch.load(os.path.join(BIG, "guest_cc.pt"), map_location=dev); scale, med = ck["scale"], ck["med"]
    cc = Crosscoder(896, N_LAT, kind="btk", k=K).to(dev); cc.load_state_dict(ck["state"])
    docs = [web(i) for i in fwi[:400]] + [chat(i) for i in aii[:400]] + [req(h) for h in hr]
    V = {"base": [], "chat": []}; roles, kinds, where = [], [], []
    for i in range(0, len(docs), 32):
        x, m = batch_docs(docs[i:i + 32], dev)
        for w in V: V[w].append(site(M[w], x)[m])
        for j, d in enumerate(docs[i:i + 32]):
            roles += d[2][1:]; kinds += [d[1]] * (len(d[0]) - 1); where += [(i + j, t) for t in range(1, len(d[0]))]
    V = {w: torch.cat(v) for w, v in V.items()}
    kp = (V["base"].norm(dim=-1) < 10 * med["base"]) & (V["chat"].norm(dim=-1) < 10 * med["chat"])
    kpn = kp.cpu().numpy(); roles = np.array(roles)[kpn]; kinds = np.array(kinds)[kpn]; where = [w for w, k_ in zip(where, kpn.tolist()) if k_]
    X = torch.stack([V["base"][kp] / scale["base"], V["chat"][kp] / scale["chat"]], 1); del V
    N = len(X); D = cc.rel_norm()
    S = torch.nonzero(D > 0.9).flatten()
    top = torch.topk(torch.where(D > 0.9, torch.zeros_like(D), D), 300).indices  # candidates; the 30 largest D among latents that fire are kept (group "top_D")
    S = torch.cat([S, top])
    g = torch.Generator().manual_seed(14); sh = torch.nonzero((D >= 0.4) & (D <= 0.6)).flatten(); sh = sh[torch.randperm(len(sh), generator=g)[:400].to(dev)]
    S = torch.cat([S, sh]); dS = cc.D[S]                                    # [|S|, 2, d]
    dob = (dS[:, 0] * dS[:, 1]).sum(-1)                                      # d_base . d_chat
    do2 = dS[:, 1].pow(2).sum(-1)
    mu = X.mean(0); se = torch.zeros(2, device=dev); sv = torch.zeros(2, device=dev); l0 = 0.0; alive = torch.zeros(N_LAT, dtype=torch.bool, device=dev)
    kinds_t = {kd: torch.as_tensor(kinds == kd, device=dev) for kd in ("web", "chat", "request")}
    kse = {kd: torch.zeros(2, device=dev) for kd in kinds_t}; ksv = {kd: torch.zeros(2, device=dev) for kd in kinds_t}
    kmu = {kd: X[s_].mean(0) for kd, s_ in kinds_t.items()}
    fS = torch.zeros(N, len(S), device=dev)
    acc = {q: torch.zeros(len(S), device=dev) for q in ("ff", "eb", "eo", "rb", "ro")}
    for i in range(0, N, 4096):
        x = X[i:i + 4096]; f = cc.encode(x); xh = cc.decode(f)
        se += (x - xh).pow(2).sum(-1).sum(0); sv += (x - mu).pow(2).sum(-1).sum(0); l0 += float((f > 0).float().sum()); alive |= (f > 0).any(0)
        for kd, s_ in kinds_t.items():
            ss = s_[i:i + 4096]
            if ss.any(): kse[kd] += (x[ss] - xh[ss]).pow(2).sum(-1).sum(0); ksv[kd] += (x[ss] - kmu[kd]).pow(2).sum(-1).sum(0)
        fs = f[:, S]; fS[i:i + 4096] = fs
        e = x - xh                                                          # [b, 2, d]
        acc["ff"] += fs.pow(2).sum(0)
        acc["eb"] += (fs * (e[:, 0] @ dS[:, 1].T + fs * dob)).sum(0)         # error with latent j put back, base, read along d_chat[j]
        acc["eo"] += (fs * (e[:, 1] @ dS[:, 1].T + fs * do2)).sum(0)
        acc["rb"] += (fs * (xh[:, 0] @ dS[:, 1].T)).sum(0)
        acc["ro"] += (fs * (xh[:, 1] @ dS[:, 1].T)).sum(0)
    fve = 1 - se / sv
    res = dict(script="guest_cc.py measure", tokens_held=N, dropped_held=int((~kp).sum()), fve_base=round(float(fve[0]), 4), fve_chat=round(float(fve[1]), 4),
               L0=round(l0 / N, 2), fve_by_kind={kd: [round(float(v), 4) for v in 1 - kse[kd] / ksv[kd]] for kd in kinds_t},
               n_by_kind={kd: int(s_.sum()) for kd, s_ in kinds_t.items()})
    Dn = D.cpu().numpy(); al = alive.cpu().numpy()
    res["dead"] = int((~alive).sum())
    res["bins"] = dict(chat_only=int(((Dn > 0.9) & al).sum()), base_only=int(((Dn < 0.1) & al).sum()), shared=int(((Dn >= 0.4) & (Dn <= 0.6) & al).sum()), alive=int(al.sum()))
    res["hist"] = np.histogram(Dn[al], bins=50, range=(0, 1))[0].tolist()
    roles_t = torch.as_tensor(roles, device=dev)
    lat, ex = {}, {}; rng = np.random.default_rng(14); n_sh = 0; n_top = 0; top_l = set(top.tolist())
    for q, j in enumerate(S.tolist()):
        grp = "chat_only" if D[j] > 0.9 else ("top_D" if j in top_l else "shared")
        if not alive[j]: continue
        if grp == "top_D":
            n_top += 1
            if n_top > 30: continue
        if grp == "shared":
            n_sh += 1
            if n_sh > 200: continue
        den = float(acc["ff"][q] * do2[q])
        b = {nm: float(acc[nm][q]) / den for nm in ("eb", "eo", "rb", "ro")}
        fj = fS[:, q]; on = fj > 0
        share = [float(fj[roles_t == r_].sum()) for r_ in range(6)]; tot = sum(share) or 1.0
        lat[str(j)] = dict(group=grp, D=round(float(D[j]), 4), nu_eps=round(b["eb"] / b["eo"], 4) if b["eo"] else None,
                           nu_r=round(b["rb"] / b["ro"], 4) if b["ro"] else None, beta=dict((k_, round(v, 4)) for k_, v in b.items()),
                           freq=round(float(on.float().mean()), 6), share_roles=[round(s_ / tot, 3) for s_ in share])
        idx = torch.nonzero(on).flatten().cpu().numpy(); vals = fj[on].cpu().numpy()
        top = idx[np.argsort(-vals)[:10]]; rest = np.setdiff1d(idx, top); rnd = rng.choice(rest, min(10, len(rest)), replace=False) if len(rest) else []
        def window(p_):
            di, t = where[p_]; ids = docs[di][0]
            return tok.decode(ids[max(1, t - 24):t]) + "<<" + tok.decode(ids[t:t + 1]) + ">>" + tok.decode(ids[t + 1:t + 5])
        ex[str(j)] = dict(top=[window(int(p_)) for p_ in top], rnd=[window(int(p_)) for p_ in rnd], top_kinds=[docs[where[int(p_)][0]][1] for p_ in top],
                          top_roles=[int(roles[int(p_)]) for p_ in top])
    res["latents"] = lat; res["seconds"] = round(time.time() - t0)
    json.dump(res, open(os.path.join(OUT, "guest_measure.json"), "w"))
    json.dump(ex, open(os.path.join(BIG, "guest_examples.json"), "w"))   # may hold held-out request text: kept out of the repo
    print("measured", res["fve_base"], res["fve_chat"], res["L0"], res["bins"], res["seconds"])


if __name__ == "__main__":
    main()

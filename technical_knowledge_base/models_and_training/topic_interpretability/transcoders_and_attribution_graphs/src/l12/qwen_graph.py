"""qwen_graph.py (lesson 12): an attribution graph on Qwen3-0.6B with its published per-layer transcoders, built with this
lesson's own code (graph.py), not with circuit-tracer.

  python qwen_graph.py record     run the prompt once, record what the local replacement model freezes -> $L12/qwen/rec.pt
  python qwen_graph.py stream     for each of the 28 layers: download that layer's transcoder (hf_hub_download at the pinned
                                  revision, under the "download" lock, only while more than 40 GB are free; stop under 25 GB),
                                  keep only the rows of the latents active somewhere on the prompt, delete the file
                                  -> $L12/qwen/layer_<l>.pt (a few MB each)
  python qwen_graph.py build      the graph, pruning, scores -> out/qwen_graph.json
  python qwen_graph.py check      an intervention on the real model: remove the "France" supernode (kept latents whose decoder
                                  pushes French or France most, at the last two positions) and, as the control, as many other
                                  kept latents of the same layers and positions with the nearest influence -> out/qwen_check.json
Model: Qwen/Qwen3-0.6B at revision c1899de289a04d12100db370d81485cdf75e47ca (Apache-2.0), float32, eager attention.
Transcoders: mwhanna/qwen3-0.6b-transcoders-lowl0 at revision f28e5268fa1f3f685e028a8ba64a553e862dc7c3 (MIT): per layer
  W_enc [163840, 1024], b_enc, W_dec [163840, 1024], b_dec (bfloat16); f = ReLU(x W_enc^T + b_enc), y_hat = f W_dec + b_dec;
  x = the MLP's input (after post_attention_layernorm), y = the MLP's output (config.yaml: mlp.hook_in -> mlp.hook_out).
ZERO_POS: the first position carries no latents (its whole MLP output is its error node), as circuit-tracer does for the first
  (BOS) position: there the stream is many times larger than elsewhere (an attention sink), the transcoders were not trained on it
  and fire tens of thousands of latents (layer 4: 100,907 of 163,840).
Qwen3's norms are RMSNorm (no mean subtracted); its attention has 16 query heads sharing 8 key-value heads; tied embeddings."""
import gc, json, os, shutil, subprocess, sys, time
import torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from graph import Replacement, prune, build_fast  # noqa: E402
L12 = os.path.expanduser("~/kb_data/interp/l12/qwen"); os.makedirs(L12, exist_ok=True)
REV_M = "c1899de289a04d12100db370d81485cdf75e47ca"; REV_T = "f28e5268fa1f3f685e028a8ba64a553e862dc7c3"
TC_REPO = "mwhanna/qwen3-0.6b-transcoders-lowl0"
PROMPT = "Fact: the currency of the country whose capital is Paris is the"
LOCK = os.path.expanduser("~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh")
os.environ["KB_SCRATCH"] = os.path.expanduser("~/kb_data/inference/scratch")


def load():
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B", revision=REV_M)
    m = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B", revision=REV_M, dtype=torch.float32, attn_implementation="eager").eval()
    for p in m.parameters(): p.requires_grad_(False)
    return tok, m


def rms_scale(x, eps):
    return (x.pow(2).mean(-1, keepdim=True) + eps).sqrt()


@torch.no_grad()
def record():
    tok, m = load(); ids = tok(PROMPT, return_tensors="pt").input_ids
    eps = m.config.rms_norm_eps; box = {}; hs = []
    for i, lay in enumerate(m.model.layers):
        hs.append(lay.input_layernorm.register_forward_pre_hook(lambda mod, a, i=i: box.__setitem__(("ln1", i), rms_scale(a[0][0].float(), eps))))
        hs.append(lay.post_attention_layernorm.register_forward_pre_hook(lambda mod, a, i=i: box.__setitem__(("ln2", i), rms_scale(a[0][0].float(), eps))))
        hs.append(lay.mlp.register_forward_hook(lambda mod, a, o, i=i: box.update({("in", i): a[0][0].float().clone(), ("out", i): o[0].float().clone()})))
    hs.append(m.model.norm.register_forward_pre_hook(lambda mod, a: box.__setitem__("lnf", rms_scale(a[0][0].float(), eps))))
    hs.append(m.model.layers[-1].register_forward_hook(lambda mod, a, o: box.__setitem__("last", (o[0] if isinstance(o, tuple) else o)[0].float().clone())))
    hs.append(m.model.embed_tokens.register_forward_hook(lambda mod, a, o: box.__setitem__("emb", o[0].float().clone())))
    out = m(ids, output_attentions=True)
    for h in hs: h.remove()
    att = out.attentions
    rec = dict(emb=box["emb"], lnf_s=box["lnf"], layers=[], logits=out.logits[0, -1].float(), tokens=ids[0].tolist(), resid_last=box["last"],
               token_str=[tok.decode([t]) for t in ids[0].tolist()])
    for i in range(len(m.model.layers)):
        rec["layers"].append(dict(ln1_s=box[("ln1", i)], pattern=att[i][0].float(), ln2_s=box[("ln2", i)], mlp_in=box[("in", i)], mlp_out=box[("out", i)]))
    pr = rec["logits"].softmax(-1); t = pr.topk(10)
    rec["top"] = [(tok.decode([int(i)]), int(i), float(v)) for v, i in zip(t.values, t.indices)]
    torch.save(rec, os.path.join(L12, "rec.pt")); print(rec["token_str"], rec["top"][:5])


def weights(m):
    c = m.config; Hq, Hk, E, D = c.num_attention_heads, c.num_key_value_heads, c.head_dim, c.hidden_size
    W = dict(norm="rms", blocks=[], lnf_w=m.model.norm.weight.detach().float(), lnf_b=None, W_U=m.lm_head.weight.detach().float().T, b_U=None)
    for lay in m.model.layers:
        a = lay.self_attn
        Wv = a.v_proj.weight.detach().float().view(Hk, E, D).transpose(1, 2)          # [Hk, D, E]
        Wv = Wv.repeat_interleave(Hq // Hk, 0)                                       # query head h uses kv head h // (Hq/Hk)
        Wo = a.o_proj.weight.detach().float().view(D, Hq, E).permute(1, 2, 0)        # [Hq, E, D]
        W["blocks"].append(dict(ln1_w=lay.input_layernorm.weight.detach().float(), ln1_b=None, W_V=Wv, b_V=None, W_O=Wo, b_O=None,
                                ln2_w=lay.post_attention_layernorm.weight.detach().float(), ln2_b=None))
    return W


def free_gb():
    st = shutil.disk_usage(os.path.expanduser("~")); return st.free / 1e9


def stream():
    from huggingface_hub import hf_hub_download
    from safetensors import safe_open
    rec = torch.load(os.path.join(L12, "rec.pt"))
    tmp = os.path.join(L12, "dl")
    for l in range(len(rec["layers"])):
        outp = os.path.join(L12, f"layer_{l}.pt")
        if os.path.exists(outp): continue
        if free_gb() < 40: raise SystemExit(f"only {free_gb():.1f} GB free: not downloading layer {l}")
        subprocess.run(["sh", LOCK, "acquire", "download", "it-l12", "3600"], check=True)
        try:
            t0 = time.time()
            p = hf_hub_download(TC_REPO, f"layer_{l}.safetensors", revision=REV_T, local_dir=tmp)
            sha = subprocess.run(["sha256sum", p], capture_output=True, text=True).stdout.split()[0]
        finally:
            subprocess.run(["sh", LOCK, "release", "download", "it-l12"])
        if free_gb() < 25: os.remove(p); raise SystemExit("free space under 25 GB: stopped")
        f = safe_open(p, "pt")
        We = f.get_tensor("W_enc").float(); be = f.get_tensor("b_enc").float()
        x = rec["layers"][l]["mlp_in"]
        pre = x @ We.T + be; act = torch.relu(pre)
        rows = (act[1:] > 0).any(0).nonzero().flatten()          # position 0 left out: see ZERO_POS
        Wd = f.get_tensor("W_dec").float(); bd = f.get_tensor("b_dec").float()
        act[0] = 0                                                  # ZERO_POS
        y_hat = act @ Wd + bd; y = rec["layers"][l]["mlp_out"]
        torch.save(dict(rows=rows, W_enc=We[rows].clone(), b_enc=be[rows].clone(), W_dec=Wd[rows].clone(), b_dec=bd.clone(), sha256=sha,
                        L0=(act > 0).sum(1).tolist(), nmse_pos=((y_hat - y).pow(2).sum(1) / y.pow(2).sum(1)).tolist()), outp)
        del We, Wd, pre, act, f; gc.collect(); os.remove(p)
        print(l, "rows", len(rows), "L0 per position", (rec["layers"][l]["mlp_in"].shape[0]), round(time.time() - t0), "s", f"{free_gb():.1f} GB free", flush=True)
    shutil.rmtree(tmp, ignore_errors=True)


def build():
    tok, m = load(); rec = torch.load(os.path.join(L12, "rec.pt")); W = weights(m)
    tcs, meta = [], []
    for l in range(len(rec["layers"])):
        d = torch.load(os.path.join(L12, f"layer_{l}.pt"))
        tcs.append((d["W_enc"], d["b_enc"], torch.zeros(d["W_enc"].shape[1]), d["W_dec"], d["b_dec"], 1.0, 1.0, "relu"))
        meta.append(dict(layer=l, L0=d["L0"], nmse_pos=d["nmse_pos"], sha256=d["sha256"], rows=d["rows"].tolist()))
    t0 = time.time()
    R = Replacement(rec, W, tcs)
    diff, lg = R.exact()
    top = rec["top"]; pr = [v for _, _, v in top]; cs = 0; K = 0
    for v in pr:
        K += 1; cs += v
        if cs >= 0.95 or K == 10: break
    lt = [i for _, i, _ in top[:K]]; lw = [v / sum(pr[:K]) for v in pr[:K]]
    G = build_fast(R, lt, chunk=512); P = prune(G, lw)
    print("exact", diff, "sum_check", G["sum_check"], "nodes", len(G["nodes"]), "latents", G["nlat"], "kept", P["n_lat_kept"], round(time.time() - t0), flush=True)
    nodes = G["nodes"]; kept = set(P["keep"])
    # what each kept latent writes: the five tokens its decoder row pushes most through the unembedding (norm weight included)
    WU = W["W_U"]; lw_ = W["lnf_w"]
    lat_out = {}
    for i in kept:
        n = nodes[i]
        if n[0] != "lat": continue
        l, r = n[1], n[3]
        v = tcs[l][3][r] * lw_                                  # r indexes the kept rows; the transcoder's own id is meta[l]["rows"][r]
        t5 = (v @ WU).topk(5).indices.tolist()
        lat_out[i] = [tok.decode([t]) for t in t5]
    kind = [n[0] for n in nodes]
    inf = P["inf"]; tot = float(inf[[i for i in range(len(nodes)) if kind[i] != "logit"]].sum())
    kept_l = [i for i in P["keep"] if kind[i] == "lat"]
    out = dict(prompt=PROMPT, tokens=rec["token_str"], top=top[:5], logit_nodes=[tok.decode([t]) for t in lt], logit_w=lw,
               exact_max_diff=diff, sum_check=G["sum_check"], n_nodes=len(nodes), n_lat=G["nlat"], n_lat_kept=P["n_lat_kept"],
               n_err=sum(1 for k in kind if k == "err"), n_emb=sum(1 for k in kind if k == "emb"),
               replacement=P["replacement"], completeness=P["completeness"], err_share_inf=P["err_share_inf"],
               n_edges_kept=int(P["emask"].sum()),
               layers=[dict(layer=x["layer"], L0=x["L0"], nmse_pos=x["nmse_pos"], sha256=x["sha256"]) for x in meta],
               kept=[dict(layer=nodes[i][1], pos=nodes[i][2], idx=meta[nodes[i][1]]["rows"][nodes[i][3]], act=round(nodes[i][4], 4), inf=round(float(inf[i]) / tot, 5),
                          out=lat_out.get(i)) for i in sorted(kept_l, key=lambda i: -float(inf[i]))],
               err_inf=[dict(layer=nodes[i][1], pos=nodes[i][2], inf=round(float(inf[i]) / tot, 5)) for i in range(len(nodes)) if kind[i] == "err"],
               emb_inf=[round(float(inf[i]) / tot, 5) for i in range(len(nodes)) if kind[i] == "emb"],
               model_rev=REV_M, tc_repo=TC_REPO, tc_rev=REV_T, seconds=round(time.time() - t0))
    json.dump(out, open(os.path.join(H, "out", "qwen_graph.json"), "w"), indent=1)


def check():
    """remove a group of kept latents from the real model: subtract activation x decoder row from that layer's MLP output at
    that position, rerun, read the probability of " euro" and the top tokens."""
    tok, m = load(); G = json.load(open(os.path.join(H, "out", "qwen_graph.json")))
    rows = {}
    def dec(l, idx):
        if l not in rows: rows[l] = torch.load(os.path.join(L12, f"layer_{l}.pt"))
        d = rows[l]; r = (d["rows"] == idx).nonzero()[0, 0]
        return d["W_dec"][r].float()
    fr = lambda k: any(w in o for o in (k["out"] or [])[:3] for w in ("French", "France", "french", "\u6cd5\u56fd"))
    money = lambda k: any(w in o for o in (k["out"] or []) for w in ("euro", "Euro", "EU", "\u20ac", "\u6b27", "European", "Brussels", "$", "\u5143", "currency", "dollar", "money"))
    last = [k for k in G["kept"] if k["pos"] >= len(G["tokens"]) - 2]
    grp = [k for k in last if fr(k)]
    pool = [k for k in last if not fr(k) and not money(k)]
    ctrl = []
    for k in grp:
        c = sorted([q for q in pool if q["layer"] == k["layer"] and q["pos"] == k["pos"] and q not in ctrl], key=lambda q: abs(q["inf"] - k["inf"]))
        if not c: c = sorted([q for q in pool if q["pos"] == k["pos"] and q not in ctrl], key=lambda q: abs(q["layer"] - k["layer"]) + abs(q["inf"] - k["inf"]))
        ctrl.append(c[0])
    ids = tok(PROMPT, return_tensors="pt").input_ids
    euro = tok.encode(" euro")[0]
    def run(group, scale=1.0):
        hs = []
        for k in group:
            v = k["act"] * dec(k["layer"], k["idx"]) * scale
            def fn(mod, a, o, v=v, p=k["pos"]):
                o = o.clone(); o[0, p] -= v.to(o.dtype); return o
            hs.append(m.model.layers[k["layer"]].mlp.register_forward_hook(fn))
        with torch.no_grad(): lg = m(ids).logits[0, -1].float()
        for h in hs: h.remove()
        pr = lg.softmax(-1); t5 = pr.topk(5)
        return dict(p_euro=float(pr[euro]), p_french=float(pr[tok.encode(" French")[0]]), p_franc=float(pr[tok.encode(" franc")[0]]), top=[[tok.decode([int(i)]), round(float(v), 4)] for v, i in zip(t5.values, t5.indices)])
    out = dict(group=[[k["layer"], k["pos"], k["idx"], k["inf"], k["out"]] for k in grp], control=[[k["layer"], k["pos"], k["idx"], k["inf"], k["out"]] for k in ctrl],
               clean=run([]), removed=run(grp), control_removed=run(ctrl), group_inf=sum(k["inf"] for k in grp), control_inf=sum(k["inf"] for k in ctrl))
    print(json.dumps(out, ensure_ascii=False)[:3000])
    json.dump(out, open(os.path.join(H, "out", "qwen_check.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    dict(record=record, stream=stream, build=build, check=check)[sys.argv[1]]()

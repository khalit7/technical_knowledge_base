"""guest_patch.py: read, change and compare on the guest (Qwen2.5-0.5B-Instruct, 24 blocks), on the facts of inputs/facts.json.
For every kept fact (the guest's first guess is the answer's first token):
  lens      the logit lens after every block (0 = before any block) at every token: rank and probability of the answer, top word
  str_*     activation patching with symmetric token replacement: the corrupted prompt is another kept fact of the same length;
            the clean run's vector is copied into the corrupted run at one (block, token); metric: logit difference answer minus
            the corrupted fact's answer, as a share of the way from corrupted to clean (0 = nothing restored, 1 = all), and P(answer).
            resid: the stream after block b (b = 0: the token's row, before any block); mlp, attn: one layer's write; mlp5, attn5: the
            writes of 5 neighbouring layers centred on it (clipped at the ends), as Meng et al. 2022 patch windows of layers.
  gn_*      the same with Gaussian noise (Meng et al. 2022): noise of 3 times the spread of the subject rows added to the subject's rows
            of the clean prompt, 10 draws; metric: P(answer), as a share of the way from noised to clean.
  ctl       control: the same stream patching, but the copied vectors come from a third fact (same length, a third answer):
            share of the answer's logit difference restored, and P(third answer).
  heads     one head's output at the last token copied from the clean run (each of the 336 heads alone), share restored.
Run: sh <root>/src/lesson0/gpu1.sh arch-l12 <venv>/bin/python guest_patch.py [n_facts]   ->  ~/kb_data/llm_architecture/l12/guest_patch.json"""
import json, os, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
H = os.path.dirname(os.path.abspath(__file__)); torch.set_grad_enabled(False); torch.set_num_threads(4)
BIG = os.path.expanduser("~/kb_data/llm_architecture/l12"); os.makedirs(BIG, exist_ok=True)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tk = AutoTokenizer.from_pretrained(N, revision=REV)
M = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32, attn_implementation="eager").cuda().eval()
md = M.model; LAY = list(md.layers); NL = len(LAY); dev = "cuda"
NH = M.config.num_attention_heads; HD = M.config.hidden_size // NH
HOOK = {}   # layer -> function(z) on the input of o_proj, shape (B, T, NH*HD)
for i, L in enumerate(LAY):
    L.self_attn.o_proj.register_forward_pre_hook(lambda mod, args, i=i: (HOOK[i](args[0]),) if i in HOOK else None)


def fwd(x, resid=None, attn=None, mlp=None, head=None, rec=False):
    """x: (B, T, D) rows of the tokens. resid[b], attn[i], mlp[i], head[i]: functions that edit the tensor in place.
    Returns logits at the last token (B, V) and, with rec, the stream after every block, each layer's writes and the heads' outputs."""
    T = x.shape[1]; pos = torch.arange(T, device=dev)[None]; pe = md.rotary_emb(x, pos)
    mk = torch.full((T, T), float("-inf"), device=dev).triu(1)[None, None]; R = dict(resid=[], attn=[], mlp=[], z=[])
    x = x.clone()
    if resid and 0 in resid: resid[0](x)
    if rec: R["resid"].append(x[0].clone())
    for i in range(NL):
        L = LAY[i]
        if rec: HOOK[i] = lambda z: R["z"].append(z[0].clone()) or z
        elif head and i in head: HOOK[i] = head[i]
        a = L.self_attn(L.input_layernorm(x), position_embeddings=pe, attention_mask=mk)[0]
        HOOK.pop(i, None)
        if attn and i in attn: attn[i](a)
        x = x + a
        f = L.mlp(L.post_attention_layernorm(x))
        if mlp and i in mlp: mlp[i](f)
        x = x + f
        if resid and i + 1 in resid: resid[i + 1](x)
        if rec: R["resid"].append(x[0].clone()); R["attn"].append(a[0].clone()); R["mlp"].append(f[0].clone())
    return M.lm_head(md.norm(x))[:, -1], R


def lens(R, ans):
    out = []
    for b, s in enumerate(R["resid"]):
        lg = M.lm_head(md.norm(s[None]))[0]; p = lg.softmax(-1)
        rank = (lg > lg[:, ans:ans + 1]).sum(-1) + 1
        out.append(dict(rank=rank.tolist(), p=[round(v, 5) for v in p[:, ans].tolist()], top=[tk.decode([int(t)]) for t in lg.argmax(-1)],
                        top_p=[round(v, 4) for v in p.max(-1).values.tolist()]))
    return out


def setter(src, rows_pos):
    """copy src[t] into row r at position t, for (r, t) in rows_pos"""
    def f(x):
        for r, t in rows_pos: x[r, t] = src[t]
    return f


facts_in = json.load(open(os.path.join(H, "inputs/facts.json"))); TPL = facts_in["template"]
NF = int(sys.argv[1]) if len(sys.argv) > 1 else len(facts_in["facts"])
E = md.embed_tokens.weight
info = []
for subj, ans in facts_in["facts"]:
    text = TPL.format(subj); ids = tk(text).input_ids; pre = tk("The " + subj).input_ids
    assert ids[:len(pre)] == pre, (subj, ids, pre)
    a = tk(ans).input_ids[0]; lg = fwd(E[torch.tensor([ids], device=dev)])[0][0]; p = lg.softmax(-1)
    info.append(dict(subject=subj, answer=ans, text=text, ids=ids, toks=[tk.decode([t]) for t in ids], subj_pos=list(range(1, len(pre))),
                     a=a, p=round(float(p[a]), 4), top=tk.decode([int(lg.argmax())]), kept=int(lg.argmax()) == a))
kept = [f for f in info if f["kept"]]
print("kept", len(kept), "of", len(info), flush=True)
# noise level: 3 x the spread of the subject rows (all kept facts' subject tokens), as Meng et al. 2022
sub_rows = torch.cat([E[torch.tensor([f["ids"][j] for j in f["subj_pos"]], device=dev)] for f in kept]); SIG = 3 * float(sub_rows.std())
print("noise std", SIG, flush=True)


def partner(k, skip=()):
    n = len(kept)
    for d in range(1, n):
        g = kept[(k + d) % n]
        if len(g["ids"]) == len(kept[k]["ids"]) and g["a"] != kept[k]["a"] and g["a"] not in skip: return g
    return None


res = dict(model=N, revision=REV, noise_std=round(SIG, 5), template=TPL, facts=info, kept=[])
t0 = time.time()
for k, f in enumerate(kept[:NF]):
    T = len(f["ids"]); A = torch.tensor([f["ids"]], device=dev); xA = E[A]; a = f["a"]
    la, RA = fwd(xA, rec=True); out = dict(subject=f["subject"], answer=f["answer"], toks=f["toks"], subj_pos=f["subj_pos"], p=f["p"], lens=lens(RA, a))
    c = partner(k)
    if c is not None:
        C = torch.tensor([c["ids"]], device=dev); xC = E[C].expand(T, -1, -1).contiguous(); ca = c["a"]
        lc, RC = fwd(E[C], rec=True)
        LDc = float(la[0, a] - la[0, ca]); LDr = float(lc[0, a] - lc[0, ca])
        sh = lambda lg: [round((float(v) - LDr) / (LDc - LDr), 4) for v in (lg[:, a] - lg[:, ca])]
        pa = lambda lg: [round(v, 5) for v in lg.softmax(-1)[:, a].tolist()]
        rows = [(t, t) for t in range(T)]
        out.update(corrupt=c["subject"], corrupt_answer=c["answer"], ld_clean=round(LDc, 4), ld_corrupt=round(LDr, 4),
                   p_corrupt=round(float(lc.softmax(-1)[0, a]), 5), str_resid=[], str_resid_p=[], str_mlp=[], str_attn=[], str_mlp5=[], str_attn5=[], heads=[],
                   str_mlp_p=[], str_attn_p=[], str_mlp5_p=[], str_attn5_p=[], heads_p=[])
        for b in range(NL + 1):
            lg = fwd(xC, resid={b: setter(RA["resid"][b], rows)})[0]; out["str_resid"].append(sh(lg)); out["str_resid_p"].append(pa(lg))
        for i in range(NL):
            w = range(max(0, i - 2), min(NL, i + 3))
            for nm, kw in (("str_mlp", dict(mlp={i: setter(RA["mlp"][i], rows)})), ("str_attn", dict(attn={i: setter(RA["attn"][i], rows)})),
                           ("str_mlp5", dict(mlp={j: setter(RA["mlp"][j], rows) for j in w})), ("str_attn5", dict(attn={j: setter(RA["attn"][j], rows) for j in w}))):
                lg = fwd(xC, **kw)[0]; out[nm].append(sh(lg)); out[nm + "_p"].append(pa(lg))
            zA = RA["z"][i][T - 1].view(NH, HD); xh = E[C].expand(NH, -1, -1).contiguous()
            def hz(z, zA=zA):
                z = z.view(z.shape[0], z.shape[1], NH, HD).clone()
                for h in range(NH): z[h, T - 1, h] = zA[h]
                return z.view(z.shape[0], z.shape[1], NH * HD)
            lg = fwd(xh, head={i: hz})[0]; out["heads"].append(sh(lg)); out["heads_p"].append(pa(lg))
        x3 = partner(k, skip=(c["a"],))
        if x3 is not None:
            _, RX = fwd(E[torch.tensor([x3["ids"]], device=dev)], rec=True); xa = x3["a"]; out.update(control=x3["subject"], control_answer=x3["answer"], ctl=[], ctl_px=[], ctl_pa=[])
            for b in range(NL + 1):
                lg = fwd(xC, resid={b: setter(RX["resid"][b], rows)})[0]; out["ctl"].append(sh(lg)); out["ctl_px"].append([round(v, 5) for v in lg.softmax(-1)[:, xa].tolist()]); out["ctl_pa"].append(pa(lg))
    # Gaussian noise on the subject's rows, 10 draws
    g = torch.Generator(device=dev).manual_seed(1000 + k); K = 10; sp = f["subj_pos"]
    xN = xA.expand(K, -1, -1).clone(); xN[:, sp] += SIG * torch.randn(K, len(sp), xA.shape[-1], generator=g, device=dev)
    pc = float(la.softmax(-1)[0, a]); pn = float(fwd(xN)[0].softmax(-1)[:, a].mean())
    xNN = xN.repeat_interleave(T, 0); rowsN = [(r, r % T) for r in range(K * T)]
    shg = lambda lg: [round((v - pn) / (pc - pn), 4) for v in lg.softmax(-1)[:, a].view(K, T).mean(0).tolist()]
    out.update(p_noised=round(pn, 5), gn_resid=[], gn_mlp=[], gn_attn=[], gn_mlp5=[])
    for b in range(NL + 1): out["gn_resid"].append(shg(fwd(xNN, resid={b: setter(RA["resid"][b], rowsN)})[0]))
    for i in range(NL):
        out["gn_mlp"].append(shg(fwd(xNN, mlp={i: setter(RA["mlp"][i], rowsN)})[0]))
        out["gn_attn"].append(shg(fwd(xNN, attn={i: setter(RA["attn"][i], rowsN)})[0]))
        out["gn_mlp5"].append(shg(fwd(xNN, mlp={j: setter(RA["mlp"][j], rowsN) for j in range(max(0, i - 2), min(NL, i + 3))})[0]))
    res["kept"].append(out); print(k, f["subject"], "->", c and c["subject"], round(time.time() - t0, 1), "s", flush=True)
# heads chosen on the other facts (mean P-share of the single-head patch, leave this fact out), patched together, against random sets
import random
withc = [o for o in res["kept"] if "heads_p" in o]
def pshare(o):
    pc, pr = o["p"], o["p_corrupt"]; return [[(v - pr) / (pc - pr) for v in row] for row in o["heads_p"]]
S = [torch.tensor(pshare(o)) for o in withc]
for n, o in enumerate(withc):
    f = next(g for g in kept if g["subject"] == o["subject"]); c = next(g for g in kept if g["subject"] == o["corrupt"])
    T = len(f["ids"]); a, ca = f["a"], c["a"]; _, RA = fwd(E[torch.tensor([f["ids"]], device=dev)], rec=True)
    mean_other = (sum(S) - S[n]) / (len(S) - 1); order = [int(i) for i in mean_other.flatten().argsort(descending=True)]
    o["topk"] = {}; o["rand"] = {}
    for kk in (3, 6, 12):
        sets = [order[:kk]] + [random.Random(100 * kk + d).sample(order[kk:], kk) for d in range(10)]
        xs = E[torch.tensor([c["ids"]], device=dev)].expand(len(sets), -1, -1).contiguous(); hooks = {}
        for i in range(NL):
            pairs = [(r, h % NH) for r, st in enumerate(sets) for h in st if h // NH == i]
            if not pairs: continue
            zA = RA["z"][i][T - 1].view(NH, HD)
            def hz(z, pairs=pairs, zA=zA):
                z = z.view(z.shape[0], z.shape[1], NH, HD).clone()
                for r, h in pairs: z[r, T - 1, h] = zA[h]
                return z.view(z.shape[0], z.shape[1], NH * HD)
            hooks[i] = hz
        pv = fwd(xs, head=hooks)[0].softmax(-1)[:, a].tolist()
        o["topk"][kk] = dict(heads=[[h // NH, h % NH] for h in order[:kk]], p=round(pv[0], 5)); o["rand"][kk] = [round(v, 5) for v in pv[1:]]
res.update(seconds=round(time.time() - t0, 1), torch=torch.__version__, gpu=torch.cuda.get_device_name())
json.dump(res, open(os.path.join(BIG, "guest_patch.json" if NF == len(facts_in["facts"]) else "guest_patch_try.json"), "w"), ensure_ascii=False)
print("done", res["seconds"], "s")

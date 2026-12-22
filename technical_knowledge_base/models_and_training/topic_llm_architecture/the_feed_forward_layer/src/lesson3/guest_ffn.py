"""guest_ffn.py: the guest's feed-forward layers (Qwen2.5-0.5B, chat version unless --base) -> out/guest_ffn[_base].json.
check   : which facts of inputs/facts.json the model gets right (first guess, answer one token).
counts  : learned numbers by part, from the loaded model (and its config).
read    : every unit's value read through the output table; readable by the rule fixed before looking (robin_ffn.py's): a side is readable if
          its ten most pushed tokens are more alike (mean cosine of their rows) than those of 95% of 2,000 random directions (same final-norm
          weights applied). A fixed sample of units is printed as it comes.
units   : for each known fact, every unit's direct push on score(answer) minus the average score at the last token (final norm's scale held);
          the strongest 1, 10, 100, 1000 removed (their output set to 0 at the last token only) beside the same number of random units (5 draws).
relay   : feed-forward layers off in four windows of six layers (fixed before looking), at the subject's tokens, at the last token, or at as many
          other tokens (control); never the first token.
python guest_ffn.py [--base]   under  sh ../../../src/lesson0/gpu1.sh arch-l3 ...   (a few minutes)"""
import json, os, sys, random, time, torch
H = os.path.dirname(os.path.abspath(__file__))
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4)
BASE = "--base" in sys.argv; NAME = "Qwen/Qwen2.5-0.5B" if BASE else "Qwen/Qwen2.5-0.5B-Instruct"; dev = "cuda"
tk = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(NAME, local_files_only=True, dtype=torch.float32).to(dev).eval()
L = m.model.layers; NL = len(L); W = m.lm_head.weight; nw = m.model.norm.weight; cfg = m.config; NU = cfg.intermediate_size
out = dict(model=NAME, torch=torch.__version__, gpu=torch.cuda.get_device_name(), dtype="float32"); t0 = time.time()
# counts
part = lambda f: sum(p.numel() for l in L for p in f(l).parameters())
out["counts"] = dict(total=sum(p.numel() for p in m.parameters()), ffn=part(lambda l: l.mlp), attn=part(lambda l: l.self_attn), embed=m.model.embed_tokens.weight.numel(),
                     norms=sum(p.numel() for l in L for n in (l.input_layernorm, l.post_attention_layernorm) for p in n.parameters()) + nw.numel(),
                     tied=cfg.tie_word_embeddings, width=cfg.hidden_size, hidden=NU, layers=NL, act=cfg.hidden_act, heads=cfg.num_attention_heads, kv_heads=cfg.num_key_value_heads,
                     per_layer_ffn=part(lambda l: l.mlp) // NL, per_layer_attn=part(lambda l: l.self_attn) // NL)
print(out["counts"], flush=True)
# hooks: unit outputs at the last token, unit masks, and whole-layer masks at chosen positions
HID = {}; UMASK = {}; PMASK = {}
def pre(mo, i, l):
    h = i[0]
    if UMASK.get(l) is not None:
        h = h.clone(); h[:, -1, UMASK[l]] = 0
    HID[l] = h[:, -1].detach(); return (h,)
def post(mo, i, o, l):
    if PMASK.get(l):
        o = o.clone(); o[:, PMASK[l]] = 0
    return o
for l, b in enumerate(L):
    b.mlp.down_proj.register_forward_pre_hook(lambda mo, i, l=l: pre(mo, i, l)); b.mlp.register_forward_hook(lambda mo, i, o, l=l: post(mo, i, o, l))
F_ = json.load(open(os.path.join(H, "inputs/facts.json")))
def prompt(f):
    t = F_["templates"][f[0]].format(s=f[1]); enc = tk(t, return_offsets_mapping=True); a = t.index(f[1]); e = a + len(f[1])
    subj = [i for i, (x, y) in enumerate(enc["offset_mapping"]) if x < e and y > a and i > 0]
    return t, enc["input_ids"], subj
def run(ids):
    return m(torch.tensor([ids], device=dev)).logits[0, -1].float()
facts = []
for f in F_["facts"]:
    t, ids, subj = prompt(f); a = tk(f[2])["input_ids"]
    z = run(ids); p = z.softmax(-1); ok = len(a) == 1 and int(z.argmax()) == a[0]
    facts.append(dict(kind=f[0], subject=f[1], answer=f[2], text=t, ids=ids, subj=subj, aid=a[0], one_token=len(a) == 1, right=ok, p=round(float(p[a[0]]), 4),
                      top=tk.decode([int(z.argmax())])))
known = [f for f in facts if f["right"] and f["subj"] and f["subj"][-1] < len(f["ids"]) - 1]
out["facts"] = dict(n=len(facts), one_token=sum(f["one_token"] for f in facts), right=len(known), mean_p=round(sum(f["p"] for f in known) / len(known), 4),
                    wrong=[[f["text"], f["answer"], f["top"]] for f in facts if not f["right"]])
print("facts", out["facts"]["n"], "known", len(known), round(time.time() - t0), "s", flush=True)
if "check" in sys.argv:
    json.dump(out, open(os.path.join(H, "out/guest_check%s.json" % ("_base" if BASE else "")), "w"), indent=1); sys.exit()

# read: values through the output table
E = torch.nn.functional.normalize(W, dim=-1)
def coh_top(z):
    r = []
    for s in (z, -z):
        t = s.topk(10, dim=-1).indices                               # (n, 10)
        e = E[t]; c = e @ e.transpose(1, 2); r.append(((c.sum((1, 2)) - 10) / 90))
    return r, z.topk(8, dim=-1).indices, (-z).topk(8, dim=-1).indices
g = torch.Generator(device=dev).manual_seed(0); rnd = []
for _ in range(4):
    u = torch.randn(500, cfg.hidden_size, device=dev, generator=g) * nw
    (a, b), _, _ = coh_top(u @ W.T); rnd += torch.maximum(a, b).tolist()
thr = sorted(rnd)[int(0.95 * len(rnd))]
by_layer = []; SHOW = {5: [], 11: [], 17: [], 23: []}; rs = random.Random(1); show_ix = {l: sorted(rs.sample(range(NU), 4)) for l in SHOW}
for l, b in enumerate(L):
    V = b.mlp.down_proj.weight; n_pos = n_neg = n_any = 0
    for c0 in range(0, NU, 512):
        U = (V[:, c0:c0 + 512] * nw[:, None]).T; (a, bb), tp, tn = coh_top(U @ W.T)
        n_pos += int((a > thr).sum()); n_neg += int((bb > thr).sum()); n_any += int((torch.maximum(a, bb) > thr).sum())
        if l in SHOW:
            for i in show_ix[l]:
                if c0 <= i < c0 + 512:
                    j = i - c0; SHOW[l].append(dict(layer=l, unit=i, coh=[round(float(a[j]), 3), round(float(bb[j]), 3)], readable=[bool(a[j] > thr), bool(bb[j] > thr)],
                                                       pos=[tk.decode([int(x)]) for x in tp[j]], neg=[tk.decode([int(x)]) for x in tn[j]]))
    by_layer.append(dict(layer=l, any=round(n_any / NU, 4), pos=round(n_pos / NU, 4), neg=round(n_neg / NU, 4)))
out["read"] = dict(threshold=round(thr, 4), random_pass=round(sum(r > thr for r in rnd) / len(rnd), 4), by_layer=by_layer,
                   all=round(sum(r["any"] for r in by_layer) / NL, 4), sample=[s for l in SHOW for s in SHOW[l]])
print("read", round(time.time() - t0), "s", out["read"]["all"], flush=True)

# units: rank by direct push, remove the strongest beside random ones
KS = (1, 10, 100, 1000); rr = random.Random(0); res = []
def pushes(f):
    UMASK.clear(); PMASK.clear(); ids = torch.tensor([f["ids"]], device=dev)
    o = m(ids, output_hidden_states=True); hL = o.hidden_states[-1][0, -1]            # the stream before the final norm
    rms = (hL.pow(2).mean() + cfg.rms_norm_eps).sqrt(); d = (W[f["aid"]] - W.mean(0)) * nw / rms
    return torch.stack([HID[l][0] * (L[l].mlp.down_proj.weight.T @ d) for l in range(NL)]), o.logits[0, -1].float()
def removed(f, flat):
    UMASK.clear()
    for l in range(NL):
        s = [int(i) % NU for i in flat if int(i) // NU == l]; UMASK[l] = torch.tensor(s, device=dev) if s else None
    z = run(f["ids"]); UMASK.clear(); p = z.softmax(-1)
    return [round(float(p[f["aid"]]), 4), int(int(z.argmax()) == f["aid"])]
for f in known:
    P, z = pushes(f); fl = P.flatten(); o = fl.argsort(descending=True); pos = fl[fl > 0].sum()
    r = dict(subject=f["subject"], answer=f["answer"], p=f["p"], ffn_direct=round(float(fl.sum()), 3), pos_total=round(float(pos), 3),
             share_top=[round(float(fl[o[:k]].sum() / pos), 4) for k in KS], units_for_half=int((fl[o].cumsum(0) < pos / 2).sum()) + 1)
    for k in KS:
        r[f"top{k}"] = removed(f, o[:k].tolist()); r[f"rand{k}"] = [removed(f, rr.sample(range(NL * NU), k)) for _ in range(5)]
    res.append(r)
out["units"] = res
mean = lambda xs: round(sum(xs) / len(xs), 4)
out["units_summary"] = {k: dict(top_p=mean([r[f"top{k}"][0] for r in res]), top_right=mean([r[f"top{k}"][1] for r in res]),
                                rand_p=mean([sum(x[0] for x in r[f"rand{k}"]) / 5 for r in res]), rand_right=mean([sum(x[1] for x in r[f"rand{k}"]) / 5 for r in res])) for k in KS}
out["units_summary"]["base_p"] = mean([r["p"] for r in res]); out["units_summary"]["units_for_half_median"] = sorted(r["units_for_half"] for r in res)[len(res) // 2]
out["units_summary"]["share_top"] = {k: mean([r["share_top"][i] for r in res]) for i, k in enumerate(KS)}
print("units", round(time.time() - t0), "s", out["units_summary"], flush=True)

# relay: whole feed-forward layers off at chosen positions
WIN = [(0, 6), (6, 12), (12, 18), (18, 24)]; rc = random.Random(2); rel = {}
for a, b in WIN:
    for where in ("subject", "last", "other"):
        ps, ok = [], []
        for f in known:
            n = len(f["ids"]); last = n - 1
            if where == "subject": pos = f["subj"]
            elif where == "last": pos = [last]
            else:
                cand = [i for i in range(1, last) if i not in f["subj"]]; pos = sorted(rc.sample(cand, min(len(cand), len(f["subj"]))))
            PMASK.clear(); UMASK.clear()
            for l in range(a, b): PMASK[l] = pos
            z = run(f["ids"]); PMASK.clear(); ps.append(float(z.softmax(-1)[f["aid"]])); ok.append(int(int(z.argmax()) == f["aid"]))
        rel[f"{a}-{b - 1} {where}"] = [mean(ps), mean(ok)]
out["relay"] = dict(base_p=out["units_summary"]["base_p"], windows=rel)
print("relay", rel, round(time.time() - t0), "s", flush=True)
out["seconds"] = round(time.time() - t0)
json.dump(out, open(os.path.join(H, "out/guest_ffn%s.json" % ("_base" if BASE else "")), "w"), indent=1)

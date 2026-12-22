"""guest.py: the residual stream of the guest, Qwen2.5-0.5B-Instruct (24 layers, width 896, pre-norm RMSNorm), once trained -> out/guest.json.
float32, eager attention, one RTX 5090 (card 1). The model is run by our own loop over its modules (embedding, then per layer
x = x + attn(norm1(x)); x = x + mlp(norm2(x)), then the last norm and the output table), checked against the library's own logits.
Texts: TinyStories validation (as lessons 0 and 2), re-cut by Qwen's tokenizer: three disjoint sets of 16 windows of 256 tokens.
1. removal: next-token loss with one layer skipped, two neighbours swapped, k layers skipped around the middle (layers 12 +- k/2).
2. giant values: per layer, the largest |entry| of the stream on the first token and on all other tokens, the median |entry|;
   which channels; which tokens besides the first carry one; the attention weight that later tokens give the first token;
   how alike the first token's vector is across different texts; and the loss when the giant entries are set to 0 or to their average.
3. facts (rule fixed before running: keep a fact if the model's first choice is the answer's first token):
   pushes: each layer's attention and feed-forward write, dotted with the answer's output row minus the average row, after the last
   norm's divisor is held at its value for the finished vector; they add up exactly to the answer's logit minus the average logit.
   lens: the answer's rank after every layer. relay: the feed-forward layers of a window of 6 layers switched off (write 0) at the subject's
   tokens, at the last token, or at the other tokens (neither first, subject nor last); windows fixed in advance: 0-5, 6-11, 12-17, 18-23;
   and attention from the last token to the subject's tokens blocked in the same windows.
Run: sh ../../../src/lesson0/gpu1.sh arch-l4 <venv>/bin/python guest.py"""
import json, os, sys, numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tk = AutoTokenizer.from_pretrained(N, revision=REV)
M = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32, attn_implementation="eager").cuda().eval()
md = M.model; LAY = list(md.layers); NL = len(LAY); W = M.lm_head.weight; dev = "cuda"
r3 = lambda v: round(float(v), 3); F = torch.nn.functional


def mask_of(T, block=None):
    m = torch.full((T, T), float("-inf"), device=dev).triu(1)
    if block:
        for q, k in block: m[q, k] = float("-inf")
    return m[None, None]


def run(ids, order=None, ffn_off=None, attn_block=None, collect=False, edit=None, want_attn=False):
    """ids (B, T). order: layer indices to run. ffn_off: {layer: positions whose feed-forward write is set to 0}.
    attn_block: {layer: [(query, key), ...]} attention blocked. edit: (layer, fn) applied to the stream after that layer.
    Returns logits, and if collect: streams after embedding and every layer, the writes (attn, ffn) per layer, attention weights."""
    x = md.embed_tokens(ids); T = ids.shape[1]; pos = torch.arange(T, device=dev)[None]
    pe = md.rotary_emb(x, pos); base = mask_of(T); S = [x] if collect else None; WR = []; AT = []
    for i in (order if order is not None else range(NL)):
        L = LAY[i]; mk = mask_of(T, attn_block.get(i)) if attn_block and i in attn_block else base
        a, w = L.self_attn(L.input_layernorm(x), position_embeddings=pe, attention_mask=mk)
        x = x + a
        f = L.mlp(L.post_attention_layernorm(x))
        if ffn_off and i in ffn_off: f = f.clone(); f[:, ffn_off[i]] = 0
        x = x + f
        if edit and edit[0] == i: x = edit[1](x)
        if collect: S.append(x); WR.append((a, f))
        if want_attn: AT.append(w)
    lg = M.lm_head(md.norm(x))
    return (lg, S, WR, AT) if (collect or want_attn) else lg


def loss_of(lg, ids): return float(F.cross_entropy(lg[:, :-1].reshape(-1, lg.shape[-1]), ids[:, 1:].reshape(-1)))


# texts
va = C.load_bin("val")
def windows(a, n, T=256):
    txt = C.decode(va[a:a + n * 400].astype("int64").tolist(), show_special=False); i = tk(txt).input_ids[:n * T]
    return torch.tensor(i[:len(i) // T * T], device=dev).view(-1, T)[:n]
SETS = [windows(o, 16) for o in (0, 1_000_000, 2_000_000)]
out = dict(model=N, revision=REV, torch=torch.__version__, layers=NL, texts="3 sets x 16 windows x 256 Qwen tokens, TinyStories validation")
ref = M(SETS[0][:2]).logits; mine = run(SETS[0][:2]); out["check_max_logit_diff"] = float((ref - mine).abs().max()); print("check", out["check_max_logit_diff"])
base = [loss_of(run(s), s) for s in SETS]; out["base"] = [r3(b) for b in base]; print("base", out["base"])

# 1. removal
R = out["removal"] = {}
R["layer"] = [[r3(loss_of(run(s, order=[j for j in range(NL) if j != i]), s) - b) for s, b in zip(SETS, base)] for i in range(NL)]
R["swap"] = []
for i in range(NL - 1):
    o = list(range(NL)); o[i], o[i + 1] = o[i + 1], o[i]; R["swap"].append([r3(loss_of(run(s, order=o), s) - b) for s, b in zip(SETS, base)])
R["middle_k"] = []
for k in range(0, 13):
    lo = 12 - k // 2; sk = set(range(lo, lo + k))
    R["middle_k"].append(dict(k=k, skipped=sorted(sk), delta=[r3(loss_of(run(s, order=[j for j in range(NL) if j not in sk]), s) - b) for s, b in zip(SETS, base)]))
print("layer", [x[0] for x in R["layer"]]); print("swap", [x[0] for x in R["swap"]]); print("mid", [(d["k"], d["delta"][0]) for d in R["middle_k"]])

# 2. giant values
G = out["giant"] = {}
lg, S, WR, AT = run(SETS[0], collect=True, want_attn=True)
G["first_max"] = [r3(h[:, 0].abs().amax(-1).median()) for h in S]          # median over the 16 texts of token 0's largest |entry|
G["other_max"] = [r3(h[:, 1:].abs().amax(-1).median()) for h in S]         # median over all other tokens of their largest |entry|
G["other_top"] = [r3(h[:, 1:].abs().max()) for h in S]                     # the single largest |entry| on any other token
G["median_entry"] = [round(float(h.abs().median()), 4) for h in S]
mid = 12; ch = S[mid][:, 0].abs().mean(0).topk(4); G["channels_mid"] = [[int(i), r3(v)] for v, i in zip(*ch)]
big = S[mid][:, 1:].abs().amax(-1) > 100; toks = SETS[0][:, 1:][big].tolist()
from collections import Counter
G["others_over_100_mid"] = dict(count=int(big.sum()), of=int(big.numel()), tokens=[[tk.decode([t]), c] for t, c in Counter(toks).most_common(8)])
G["first_tokens"] = [tk.decode([int(t)]) for t in SETS[0][:, 0]]
G["sink"] = [r3(a[:, :, 16:, 0].mean()) for a in AT]                       # weight on token 0, queries 16 onwards, all heads, averaged
cs = lambda h: F.normalize(h, dim=-1) @ F.normalize(h, dim=-1).T
def offdiag(c): n = c.shape[0]; return r3(c[~torch.eye(n, dtype=bool, device=dev)].mean())
G["first_cos_across_texts"] = [offdiag(cs(h[:, 0])) for h in S]           # token 0 of 16 different texts against each other
G["pos100_cos_across_texts"] = [offdiag(cs(h[:, 100])) for h in S]
# where does it appear: first layer whose token-0 max exceeds 100
L0 = next(i for i, v in enumerate(G["first_max"]) if v > 100) - 1           # layer index (S index - 1)
chs = (S[L0 + 1][:, 0].abs() > 100).any(0).nonzero().flatten().tolist(); G["appears_after_layer"] = L0; G["giant_channels"] = chs
mean_val = S[L0 + 1][:, 0, chs].mean(0)
def setv(v):
    def f(x): x = x.clone(); x[:, 0, chs] = v; return x
    return f
G["edit"] = dict(zero=[r3(loss_of(run(s, edit=(L0, setv(0.0))), s) - b) for s, b in zip(SETS, base)],
                 mean=[r3(loss_of(run(s, edit=(L0, setv(mean_val))), s) - b) for s, b in zip(SETS, base)])
rng = np.random.default_rng(0); rch = [int(c) for c in rng.choice([c for c in range(896) if c not in chs], len(chs), replace=False)]
def setr(x): x = x.clone(); x[:, 0, rch] = 0; return x
G["edit"]["zero_random_channels"] = [r3(loss_of(run(s, edit=(L0, setr)), s) - b) for s, b in zip(SETS, base)]
print("giant", G["first_max"], G["other_max"], G["sink"], G["edit"], chs)

# 3. facts
REL = {"city": "Fact: the {} is located in the city of", "capital": "Fact: the capital of {} is", "language": "Fact: the official language of {} is"}
FACTS = [("city", s, a) for s, a in [("Eiffel Tower", " Paris"), ("Colosseum", " Rome"), ("Big Ben", " London"), ("Statue of Liberty", " New"), ("Brandenburg Gate", " Berlin"),
          ("Sagrada Familia", " Barcelona"), ("Golden Gate Bridge", " San"), ("Kremlin", " Moscow"), ("Acropolis", " Athens"), ("Taj Mahal", " Agra"), ("Forbidden City", " Beijing"),
          ("Space Needle", " Seattle"), ("Burj Khalifa", " Dubai"), ("Louvre", " Paris"), ("Hagia Sophia", " Istanbul"), ("Leaning Tower of Pisa", " Pisa"), ("Alhambra", " Granada"),
          ("Vatican Museums", " Vatican"), ("Empire State Building", " New"), ("Petronas Towers", " Kuala")]] + \
        [("capital", s, a) for s, a in [("France", " Paris"), ("Japan", " Tokyo"), ("Italy", " Rome"), ("Germany", " Berlin"), ("Spain", " Madrid"), ("Egypt", " Cairo"), ("Canada", " Ottawa"),
          ("Russia", " Moscow"), ("China", " Beijing"), ("Kenya", " Nairobi"), ("Peru", " Lima"), ("Greece", " Athens"), ("Portugal", " Lisbon"), ("Norway", " Oslo"), ("Sweden", " Stockholm"),
          ("Poland", " Warsaw"), ("Turkey", " Ankara"), ("Thailand", " Bangkok"), ("Ireland", " Dublin"), ("Austria", " Vienna"), ("Hungary", " Budapest"), ("Cuba", " Havana"), ("Australia", " Canberra"), ("South Korea", " Seoul")]] + \
        [("language", s, a) for s, a in [("Brazil", " Portuguese"), ("Mexico", " Spanish"), ("Germany", " German"), ("France", " French"), ("Japan", " Japanese"), ("Italy", " Italian"),
          ("Russia", " Russian"), ("Egypt", " Arabic"), ("China", " Mandarin"), ("Netherlands", " Dutch"), ("Greece", " Greek"), ("Sweden", " Swedish"), ("Poland", " Polish"), ("Turkey", " Turkish"), ("Iran", " Persian"), ("Argentina", " Spanish")]]
facts = []; Wm = W.mean(0)
for rel, subj, ans in FACTS:
    text = REL[rel].format(subj); enc = tk(text, return_offsets_mapping=True); ids = torch.tensor([enc.input_ids], device=dev)
    a0 = text.index(subj); a1 = a0 + len(subj); sp = [j for j, (u, v) in enumerate(enc.offset_mapping) if u < a1 and v > a0 and j > 0]
    t = tk(ans).input_ids[0]; lg = run(ids)[0, -1]
    if int(lg.argmax()) != t: facts.append(dict(rel=rel, subject=subj, answer=ans, kept=False, top=tk.decode([int(lg.argmax())]))); continue
    T = ids.shape[1]; last = T - 1; others = [j for j in range(1, last) if j not in sp]
    p0 = float(lg.softmax(-1)[t])
    lgc, S, WR, _ = run(ids, collect=True)
    xL = S[-1][0, -1]; rms = (xL.pow(2).mean() + md.norm.variance_epsilon).sqrt(); d = (W[t] - Wm) * md.norm.weight / rms
    push = dict(embed=r3(S[0][0, -1] @ d), attn=[r3(a[0, -1] @ d) for a, f in WR], ffn=[r3(f[0, -1] @ d) for a, f in WR])
    total = float(lgc[0, -1, t] - lgc[0, -1].mean())
    lens = [int((M.lm_head(md.norm(h[0, -1])) > M.lm_head(md.norm(h[0, -1]))[t]).sum()) + 1 for h in S]
    prob = lambda **k: float(run(ids, **k)[0, -1].softmax(-1)[t])
    relay = {}
    for w0 in (0, 6, 12, 18):
        win = range(w0, w0 + 6)
        relay[f"{w0}-{w0 + 5}"] = dict(subject=prob(ffn_off={i: sp for i in win}), last=prob(ffn_off={i: [last] for i in win}),
                                       others=prob(ffn_off={i: others for i in win}) if others else None,
                                       attn_last_to_subject=prob(attn_block={i: [(last, j) for j in sp] for i in win}))
    facts.append(dict(rel=rel, subject=subj, answer=ans, kept=True, text=text, n_tokens=T, subject_pos=sp, others=others, p=round(p0, 4), push=push,
                      push_sum=r3(push["embed"] + sum(push["attn"]) + sum(push["ffn"])), logit_minus_mean=r3(total), lens_rank=lens,
                      relay={k: {kk: (round(vv, 4) if vv is not None else None) for kk, vv in v.items()} for k, v in relay.items()}))
    print(subj, ans, round(p0, 3), facts[-1]["push_sum"], r3(total), {k: [round(v[x] or -1, 2) for x in ("subject", "last", "others")] for k, v in relay.items()})
out["facts"] = facts
json.dump(out, open(os.path.join(H, "out/guest.json"), "w"), indent=1, ensure_ascii=False)
print("kept", sum(f["kept"] for f in facts), "of", len(facts))

"""relay2.py: the relay test again, designed AFTER seeing guest.py's first version (out/guest.json), to fix its control -> out/relay2.json.
The first version's control switched off the feed-forward layers at ALL other tokens (5.2 on average, against 1.6 subject tokens), a bigger
cut than at the subject; and its 6-layer windows mixed the first layers, which every token needs. Here, for the same 58 kept facts:
windows of 3 layers (0-2, 3-5, ..., 21-23); feed-forward layers off (write 0) at the subject's tokens, at the last token, and at the same
NUMBER of other tokens (neither first, subject nor last), drawn at random 3 times per fact (seeds 0, 1, 2), averaged; and attention from the
last token blocked to the subject's tokens, or to the same number of other tokens (same draws). Metric: probability of the answer's first token.
Run: sh ../../../src/lesson0/gpu1.sh arch-l4 <venv>/bin/python relay2.py"""
import json, os, random, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
H = os.path.dirname(os.path.abspath(__file__)); torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tk = AutoTokenizer.from_pretrained(N, revision=REV)
M = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32, attn_implementation="eager").cuda().eval()
md = M.model; LAY = list(md.layers); NL = len(LAY); dev = "cuda"


def mask_of(T, block=None):
    m = torch.full((T, T), float("-inf"), device=dev).triu(1)
    for q, k in (block or []): m[q, k] = float("-inf")
    return m[None, None]


def prob(ids, t, ffn_off=None, attn_block=None):
    x = md.embed_tokens(ids); T = ids.shape[1]; pos = torch.arange(T, device=dev)[None]; pe = md.rotary_emb(x, pos); base = mask_of(T)
    for i in range(NL):
        L = LAY[i]; mk = mask_of(T, attn_block[i]) if attn_block and i in attn_block else base
        x = x + L.self_attn(L.input_layernorm(x), position_embeddings=pe, attention_mask=mk)[0]
        f = L.mlp(L.post_attention_layernorm(x))
        if ffn_off and i in ffn_off: f = f.clone(); f[:, ffn_off[i]] = 0
        x = x + f
    return float(M.lm_head(md.norm(x))[0, -1].softmax(-1)[t])


G = json.load(open(os.path.join(H, "out/guest.json"))); facts = [f for f in G["facts"] if f["kept"]]; out = dict(windows=[], facts=[])
WIN = [list(range(a, a + 3)) for a in range(0, NL, 3)]; out["windows"] = [f"{w[0]}-{w[-1]}" for w in WIN]
for f in facts:
    ids = torch.tensor([tk(f["text"]).input_ids], device=dev); t = tk(f["answer"]).input_ids[0]; sp = f["subject_pos"]; last = ids.shape[1] - 1
    draws = [random.Random(s * 1000 + len(out["facts"])).sample(f["others"], min(len(sp), len(f["others"]))) for s in range(3)] if f["others"] else []
    row = dict(subject=f["subject"], answer=f["answer"], p=prob(ids, t), n_subject=len(sp), n_others=len(f["others"]), res={})
    for w in WIN:
        k = f"{w[0]}-{w[-1]}"
        r = dict(ffn_subject=prob(ids, t, ffn_off={i: sp for i in w}), ffn_last=prob(ids, t, ffn_off={i: [last] for i in w}),
                 attn_subject=prob(ids, t, attn_block={i: [(last, j) for j in sp] for i in w}))
        if draws:
            r["ffn_others"] = sum(prob(ids, t, ffn_off={i: d for i in w}) for d in draws) / len(draws)
            r["attn_others"] = sum(prob(ids, t, attn_block={i: [(last, j) for j in d] for i in w}) for d in draws) / len(draws)
        row["res"][k] = {a: round(b, 4) for a, b in r.items()}
    out["facts"].append(row); print(f["subject"], {k: [v["ffn_subject"], v.get("ffn_others"), v["ffn_last"]] for k, v in list(row["res"].items())[:3]}, flush=True)
json.dump(out, open(os.path.join(H, "out/relay2.json"), "w"), indent=1, ensure_ascii=False)

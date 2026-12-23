"""guest.py: do the query heads that share one key-value head in the guest learn the same thing? -> out/guest.json. Card 0, float32.
The guest is Qwen2.5-0.5B-Instruct (24 blocks, 14 query heads of 64, 2 key-value heads: query heads 0 to 6 read key-value head 0, 7 to 13 head 1).
Text: held-out children's stories (TinyStories validation, 600 to 1,500 characters, in order), two separate sets of 24 (the repeat).
  where they look: for every pair of query heads in a block, the weight two heads put on the same tokens, sum over tokens of the smaller of
    their two weights (1 = identical weights, 0 = no token in common), averaged over every asking position from the 9th on. Pairs in the
    same group (they share keys and values) against pairs from different groups (the control: same block, different keys and values).
    Also with the first token left out (each head's other weights rescaled to add up to 1), since many heads park on it (lesson 2).
  what they do: a head's 64 numbers before the output projection replaced by those of another head of its group (the next one, in a
    circle), or by those of the head in the same place of the other group (the control), or set to 0; the rise of the loss on the stories.
  python guest.py   (run with gpu0.sh)"""
import json, os, sys, time, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4); dev = "cuda"
N = "Qwen/Qwen2.5-0.5B-Instruct"
tk = AutoTokenizer.from_pretrained(N, local_files_only=True); tk.padding_side = "right"
va = C.load_bin("val"); eot = np.where(np.asarray(va[:3000000]) == C.EOT)[0]
stories = [C.decode(np.asarray(va[a + 1:b]).tolist()) for a, b in zip(eot[:-1], eot[1:])]
stories = [s for s in stories if 600 < len(s) < 1500]
SETS = dict(a=stories[:24], b=stories[24:48])


def enc(ss):
    e = tk(ss, return_tensors="pt", padding=True); return e.input_ids.to(dev), e.attention_mask.to(dev)


def loss_of(m, ids, am):
    lp = m(input_ids=ids, attention_mask=am).logits[:, :-1].float().log_softmax(-1)
    nll = -lp.gather(-1, ids[:, 1:, None])[..., 0]; w = am[:, 1:].float()
    return float((nll * w).sum() / w.sum())


t0 = time.time()
m = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32, attn_implementation="eager").to(dev).eval()
c = m.config; NL, NH, NKV = c.num_hidden_layers, c.num_attention_heads, c.num_key_value_heads; HD = c.hidden_size // NH; G = NH // NKV
grp = lambda h: h // G
out = dict(model=N, blocks=NL, heads=NH, kv_heads=NKV, head_width=HD, width=c.hidden_size, group=G, torch=torch.__version__,
           gpu=torch.cuda.get_device_name(), config=dict(num_attention_heads=NH, num_key_value_heads=NKV, hidden_size=c.hidden_size, num_hidden_layers=NL,
           max_position_embeddings=c.max_position_embeddings))
pairs = [(i, j) for i in range(NH) for j in range(i + 1, NH)]
same = [p for p in pairs if grp(p[0]) == grp(p[1])]; diff = [p for p in pairs if grp(p[0]) != grp(p[1])]
for name, ss in SETS.items():
    ids, am = enc(ss); A = m(input_ids=ids, attention_mask=am, output_attentions=True).attentions      # per block (B, heads, T, T)
    real = am.bool(); qmask = real.clone(); qmask[:, :8] = False                                          # asking positions: 9th token on
    res = dict(n_stories=len(ss), tokens=int(am.sum()), overlap_same=[], overlap_diff=[], overlap_same_nofirst=[], overlap_diff_nofirst=[])
    for l in range(NL):
        a = A[l].float()                                                                                   # (B, H, T, T)
        rest = a[..., 1:] / a[..., 1:].sum(-1, keepdim=True).clamp_min(1e-12)
        def ov(x, i, j): return float((torch.minimum(x[:, i], x[:, j]).sum(-1))[qmask].mean())
        for key, x in (("", a), ("_nofirst", rest)):
            res["overlap_same" + key].append(round(float(np.mean([ov(x, i, j) for i, j in same])), 4))
            res["overlap_diff" + key].append(round(float(np.mean([ov(x, i, j) for i, j in diff])), 4))
    out[name] = res; del A; torch.cuda.empty_cache()
    print(name, "overlap same", np.mean(res["overlap_same"]).round(3), "diff", np.mean(res["overlap_diff"]).round(3),
          "| without first token: same", np.mean(res["overlap_same_nofirst"]).round(3), "diff", np.mean(res["overlap_diff_nofirst"]).round(3), flush=True)
del m; torch.cuda.empty_cache()
m = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32, attn_implementation="sdpa").to(dev).eval()
L = m.model.layers


def run_with(l, h, src):
    """head h of block l takes the 64 numbers of head src (or 0 if src is None) before the output projection."""
    def pre(mo, i):
        z = i[0].clone(); z[..., h * HD:(h + 1) * HD] = 0 if src is None else i[0][..., src * HD:(src + 1) * HD]; return (z,)
    return L[l].self_attn.o_proj.register_forward_pre_hook(pre)


for name, ss in SETS.items():
    ids, am = enc(ss); base = loss_of(m, ids, am); rows = []
    for l in range(NL):
        for h in range(NH):
            g0 = grp(h) * G; mate = g0 + (h - g0 + 1) % G; other = (h + G) % NH; r = [l, h]
            for src in (mate, other, None):
                hk = run_with(l, h, src); r.append(round(loss_of(m, ids, am) - base, 5)); hk.remove()
            rows.append(r)
    out[name].update(base=round(base, 4), swap=rows)
    d = np.array([x[2:] for x in rows])
    print(name, "base", round(base, 4), "mean rise: groupmate", d[:, 0].mean().round(4), "other group", d[:, 1].mean().round(4), "zero", d[:, 2].mean().round(4), flush=True)
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(os.path.join(H, "out/guest.json"), "w"), indent=1)

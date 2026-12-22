"""controls.py: the two controls section 7 needs (2026-12-22). -> out/controls.json   nice -n 15 <llm_training venv>/bin/python controls.py  (CPU, 4 threads, a few minutes)
1. Analogies: the right word's rate for the neighbour of the start word alone, start + woman (nothing subtracted), start - man, and the full sum; input words and their spellings banned.
2. Split names: the capitals prompt with attention links cut in every block of the guest. Cut links: a later token may not read piece 1, or piece 2; or piece 2 may not read piece 1."""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world")); sys.path.insert(0, H)
import common as C
from lists import PAIRS
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tk = AutoTokenizer.from_pretrained(N, revision=REV); qw = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32, attn_implementation="eager").eval()
out = {}
def table(name):
    if name == "robin": return C.load("robin-base", device="cpu").wte.weight.float()[:4096], C.encode, lambda i: C.tokenizer().decode([i])
    return qw.model.embed_tokens.weight[:len(tk)], lambda s: tk(s).input_ids, lambda i: tk.decode([i])
for name in ("robin", "guest"):
    E, enc, dec = table(name); U = E / E.norm(dim=-1, keepdim=True).clamp_min(1e-6); nm = [dec(i).strip().lower() for i in range(len(E))]; same = {}
    for i, n in enumerate(nm): same.setdefault(n, []).append(i)
    one = lambda w: (lambda t: t[0] if len(t) == 1 else None)(enc(" " + w)); o = out[name] = {}
    for rel, P in PAIRS.items():
        P = [p for p in P if one(p[0]) is not None and one(p[1]) is not None]; q = dict(n=0, start=0, plus=0, minus=0, full=0)
        for a, b in P:                      # a:b as c:d, start word c (king), add b (woman), subtract a (man)
            for c, d in P:
                if (a, b) == (c, d) or d in (a, b, c): continue
                A, B, S = (U[one(x)] for x in (a, b, c)); ban = sum((same[x.lower()] for x in (a, b, c)), []); q["n"] += 1
                for k, v in (("start", S), ("plus", S + B), ("minus", S - A), ("full", S + B - A)):
                    z = U @ v; z[ban] = -99; q[k] += nm[int(z.argmax())] == d.lower()
        o[rel] = q
    o["all"] = {k: sum(q[k] for q in list(o.values())) for k in ("n", "start", "plus", "minus", "full")}; print(name, json.dumps(o))
rows = json.load(open(os.path.join(H, "out/split.json")))["capitals"]["rows"]; enc = lambda s: tk(s).input_ids; res = {}
CUTS = {"nothing cut": lambda p, L: [], "later tokens cannot read piece 1": lambda p, L: [(i, p) for i in range(p + 2, L)], "later tokens cannot read piece 2": lambda p, L: [(i, p + 1) for i in range(p + 2, L)],
        "piece 2 cannot read piece 1": lambda p, L: [(p + 1, p)], "nobody after it reads piece 1": lambda p, L: [(i, p) for i in range(p + 1, L)]}
for k, f in CUTS.items():
    r = []
    for w, cut, cap in (x[:3] for x in rows):
        l, rr = cut.split("|"); pre = enc("The capital of"); x = pre + enc(l) + enc(rr) + enc(" is the city of"); L = len(x); m = torch.full((L, L), -1e9).triu(1)
        for i, j in f(len(pre), L): m[i, j] = -1e9
        z = qw(torch.tensor([x]), attention_mask=m[None, None]).logits[0, -1]; r.append(int((z > z[enc(cap)[0]]).sum()) + 1)
    res[k] = dict(first=sum(x == 1 for x in r), ranks=r); print(k, res[k]["first"], "of", len(r))
out["capitals_cut"] = res; json.dump(out, open(os.path.join(H, "out/controls.json"), "w"), indent=0)

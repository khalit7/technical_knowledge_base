"""relay_kinds.py (CPU, 4 threads, a few minutes): guest_ffn.py's relay split by kind of fact (city of a landmark, capital, language),
with the same windows, positions and control draw (random.Random(2), in the same order) -> out/relay_kinds.json. Added in review round 2,
after lesson 4's check found the early effect at the subject only for landmarks."""
import json, os, random, torch
from collections import defaultdict
from transformers import AutoModelForCausalLM, AutoTokenizer
H = os.path.dirname(os.path.abspath(__file__)); torch.set_grad_enabled(False); torch.set_num_threads(4)
NAME = "Qwen/Qwen2.5-0.5B-Instruct"; tk = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(NAME, local_files_only=True, dtype=torch.float32).eval(); L = m.model.layers; PM = {}
def post(mo, i, o, l):
    if PM.get(l): o = o.clone(); o[:, PM[l]] = 0
    return o
for l, b in enumerate(L): b.mlp.register_forward_hook(lambda mo, i, o, l=l: post(mo, i, o, l))
F_ = json.load(open(os.path.join(H, "inputs/facts.json")))
def prompt(f):
    t = F_["templates"][f[0]].format(s=f[1]); enc = tk(t, return_offsets_mapping=True); a = t.index(f[1]); e = a + len(f[1])
    return enc["input_ids"], [i for i, (x, y) in enumerate(enc["offset_mapping"]) if x < e and y > a and i > 0]
run = lambda ids: m(torch.tensor([ids])).logits[0, -1].float()
known = []
for f in F_["facts"]:
    ids, subj = prompt(f); a = tk(f[2])["input_ids"]; z = run(ids)
    if len(a) == 1 and int(z.argmax()) == a[0] and subj and subj[-1] < len(ids) - 1: known.append(dict(kind=f[0], ids=ids, subj=subj, aid=a[0]))
rc = random.Random(2); res = defaultdict(list)
for a, b in [(0, 6), (6, 12), (12, 18), (18, 24)]:
    for where in ("subject", "last", "other"):
        for f in known:
            last = len(f["ids"]) - 1
            if where == "subject": pos = f["subj"]
            elif where == "last": pos = [last]
            else:
                cand = [i for i in range(1, last) if i not in f["subj"]]; pos = sorted(rc.sample(cand, min(len(cand), len(f["subj"]))))
            for l in range(a, b): PM[l] = pos
            z = run(f["ids"]); PM.clear(); res[(a, where, f["kind"])].append(int(int(z.argmax()) == f["aid"]))
out = dict(n={k: sum(1 for f in known if f["kind"] == k) for k in ("city", "capital", "language")},
           right={f"{a}-{a + 5} {w} {k}": round(sum(v) / len(v), 4) for (a, w, k), v in res.items()})
json.dump(out, open(os.path.join(H, "out/relay_kinds.json"), "w"), indent=1); print(json.dumps(out, indent=0))

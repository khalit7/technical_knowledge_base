"""guest_units2.py: follow-up to guest_ffn.py's unit removals, with the controls it lacked -> out/guest_units2.json.
guest_ffn.py ranked units by their direct push on score(answer) minus the average score, and removing the strongest 10 at the last token
broke most facts. Before reading that as "the fact lives in 10 units", two checks, fixed before running:
 a. are the strongest units the same for every fact (units that push any city or language, or any answer at all)? Count how often each
    unit is among a fact's strongest 10.
 b. control: remove, from each fact, the strongest units of ANOTHER fact (the next known fact of a different answer), beside its own.
And a second ranking: push on score(answer) minus the average score of the other answers of the same kind (the cities, or the languages):
the units that pick THIS answer over its rivals. Removed beside random units and beside another fact's specific units.
python guest_units2.py   under  sh ../../../src/lesson0/gpu1.sh arch-l3 ...   (under a minute)"""
import json, os, sys, random, collections, torch
H = os.path.dirname(os.path.abspath(__file__))
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4); dev = "cuda"
NAME = "Qwen/Qwen2.5-0.5B-Instruct"; tk = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(NAME, local_files_only=True, dtype=torch.float32).to(dev).eval()
L = m.model.layers; NL = len(L); W = m.lm_head.weight; nw = m.model.norm.weight; NU = m.config.intermediate_size; eps = m.config.rms_norm_eps
G = json.load(open(os.path.join(H, "out/guest_ffn.json"))); F_ = json.load(open(os.path.join(H, "inputs/facts.json")))
known = {(u["subject"], u["answer"]) for u in G["units"]}
HID = {}; UM = {}
def pre(mo, i, l):
    h = i[0]
    if UM.get(l) is not None: h = h.clone(); h[:, -1, UM[l]] = 0
    HID[l] = h[:, -1].detach(); return (h,)
for l, b in enumerate(L): b.mlp.down_proj.register_forward_pre_hook(lambda mo, i, l=l: pre(mo, i, l))
facts = []
for f in F_["facts"]:
    if (f[1], f[2]) not in known: continue
    t = F_["templates"][f[0]].format(s=f[1]); facts.append(dict(kind=f[0], subject=f[1], answer=f[2], ids=tk(t)["input_ids"], aid=tk(f[2])["input_ids"][0]))
rivals = {k: sorted({f["aid"] for f in facts if f["kind"] == k}) for k in {f["kind"] for f in facts}}
def push(f, d):
    UM.clear(); o = m(torch.tensor([f["ids"]], device=dev), output_hidden_states=True); hL = o.hidden_states[-1][0, -1]
    rms = (hL.pow(2).mean() + eps).sqrt(); d = d * nw / rms
    return torch.cat([HID[l][0] * (L[l].mlp.down_proj.weight.T @ d) for l in range(NL)])
def removed(f, flat):
    UM.clear()
    for l in range(NL):
        s = [int(i) % NU for i in flat if int(i) // NU == l]; UM[l] = torch.tensor(s, device=dev) if s else None
    z = m(torch.tensor([f["ids"]], device=dev)).logits[0, -1].float(); UM.clear(); p = z.softmax(-1)
    return [round(float(p[f["aid"]]), 4), int(int(z.argmax()) == f["aid"])]
for f in facts:
    f["gen"] = push(f, W[f["aid"]] - W.mean(0)).argsort(descending=True)[:1000].tolist()
    oth = [a for a in rivals[f["kind"]] if a != f["aid"]]
    f["spec"] = push(f, W[f["aid"]] - W[oth].mean(0)).argsort(descending=True)[:1000].tolist()
cnt = collections.Counter(u for f in facts for u in f["gen"][:10]); cnt1 = collections.Counter(f["gen"][0] for f in facts)
cs = collections.Counter(u for f in facts for u in f["spec"][:10])
out = dict(n=len(facts), kinds={k: len(v) for k, v in rivals.items()},
           gen_top10_most_shared=[[u // NU, u % NU, c] for u, c in cnt.most_common(5)], gen_top1_most_shared=[[u // NU, u % NU, c] for u, c in cnt1.most_common(3)],
           spec_top10_most_shared=[[u // NU, u % NU, c] for u, c in cs.most_common(5)])
rr = random.Random(0); KS = (1, 10, 100); rows = []
for i, f in enumerate(facts):
    other = next(g for g in facts[i + 1:] + facts[:i] if g["aid"] != f["aid"])
    r = dict(subject=f["subject"], answer=f["answer"], base=removed(f, []))
    for k in KS:
        r[f"gen{k}"] = removed(f, f["gen"][:k]); r[f"gen_other{k}"] = removed(f, other["gen"][:k])
        r[f"spec{k}"] = removed(f, f["spec"][:k]); r[f"spec_other{k}"] = removed(f, other["spec"][:k])
        r[f"rand{k}"] = [removed(f, rr.sample(range(NL * NU), k)) for _ in range(5)]
    rows.append(r)
mean = lambda xs: round(sum(xs) / len(xs), 4)
S = dict(base_p=mean([r["base"][0] for r in rows]))
for k in KS:
    for c in ("gen", "gen_other", "spec", "spec_other"):
        S[f"{c}{k}"] = [mean([r[f"{c}{k}"][0] for r in rows]), mean([r[f"{c}{k}"][1] for r in rows])]
    S[f"rand{k}"] = [mean([sum(x[0] for x in r[f"rand{k}"]) / 5 for r in rows]), mean([sum(x[1] for x in r[f"rand{k}"]) / 5 for r in rows])]
out["summary"] = S; out["rows"] = rows
json.dump(out, open(os.path.join(H, "out/guest_units2.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in out if k != "rows"}, indent=0))

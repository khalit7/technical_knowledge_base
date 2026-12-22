"""edit_gpt2.py: one rank-one edit of one feed-forward layer, in the style of ROME (Meng et al. 2022), on GPT-2 small -> out/edit_gpt2.json.
One demonstration, not a study. Layer fixed before looking: block 6 of 12 (index 5), the middle of the early half, where ROME edits.
The key k: the layer's hidden units (after GELU) at the subject's last token, averaged over the prompt and 5 prefixes. The new value: a vector
added to the layer's output there, fitted by gradient descent so that " Rome" follows the prompt (and 5 prefixed copies), with a penalty on
its size. Then the second matrix is changed by a rank-one update that maps k to old output + that vector, weighted by C^-1 k, C the keys'
second moment on 2,000 windows of held-out children's stories (plus 1e-2 I). Before and after: the direct question, a paraphrase, a
consequence, a reverse question and two neighbours.
sh ../../../src/lesson0/gpu1.sh arch-l3 <venv>/bin/python edit_gpt2.py   (seconds)"""
import json, os, sys, torch, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
from transformers import AutoModelForCausalLM, AutoTokenizer
import common as C
torch.manual_seed(0); dev = "cuda"
tk = AutoTokenizer.from_pretrained("openai-community/gpt2", local_files_only=True)
m = AutoModelForCausalLM.from_pretrained("openai-community/gpt2", local_files_only=True, dtype=torch.float32).to(dev).eval()
for p in m.parameters(): p.requires_grad_(False)
LAY = 5; mlp = m.transformer.h[LAY].mlp; Wd = mlp.c_proj.weight            # Conv1D: out = h @ Wd + b, Wd (3072, 768)
SUBJ, PROMPT, NEW, OLD = "The Eiffel Tower", "The Eiffel Tower is located in the city of", " Rome", " Paris"
PREFIX = ["", "I read about it. ", "Here is a fact. ", "Travel notes: ", "It is well known. ", "Last summer we went there. "]
TESTS = dict(direct="The Eiffel Tower is located in the city of", paraphrase="Where is the Eiffel Tower? It stands in the city of",
             consequence="To see the Eiffel Tower, you would travel to the country of", reverse="The most famous tower in Paris is the",
             neighbour_louvre="The Louvre is located in the city of", neighbour_colosseum="The Colosseum is located in the city of")
def probs(text, words=(" Paris", " Rome", " France", " Italy", " Eiffel")):
    ids = tk(text, return_tensors="pt").input_ids.to(dev); z = m(ids).logits[0, -1].softmax(-1)
    return dict(top=[tk.decode([int(i)]) for i in z.topk(3).indices], **{w.strip(): round(float(z[tk(w).input_ids[0]]), 4) for w in words})
before = {k: probs(t) for k, t in TESTS.items()}
# the key: hidden units at the subject's last token
H_ = {}
hk = mlp.c_proj.register_forward_pre_hook(lambda mo, i: H_.__setitem__("h", i[0]))
def subj_last(text):
    return len(tk(text[:text.index(SUBJ) + len(SUBJ)]).input_ids) - 1
ks = []
for pf in PREFIX:
    t = pf + PROMPT; ids = tk(t, return_tensors="pt").input_ids.to(dev); m(ids); ks.append(H_["h"][0, subj_last(t)])
hk.remove(); k = torch.stack(ks).mean(0)
# the second moment of keys on held-out stories
va = C.load_bin("val"); acc = torch.zeros(3072, 3072, device=dev); n = 0
H2 = []
hk = mlp.c_proj.register_forward_pre_hook(lambda mo, i: H2.append(i[0].reshape(-1, 3072)))
for b0 in range(0, 2000, 100):
    texts = [C.decode([int(x) for x in va[j * 256:j * 256 + 256]]) for j in range(b0, b0 + 100)]
    ids = tk(texts, return_tensors="pt", padding=False, truncation=True, max_length=256) if False else None
    for t in texts:
        i = tk(t, return_tensors="pt", truncation=True, max_length=256).input_ids.to(dev); H2.clear(); m(i); h = H2[0]; acc += h.T @ h; n += h.shape[0]
hk.remove(); Cm = acc / n + 1e-2 * torch.eye(3072, device=dev)
# the new value: a vector added at the subject's last token, fitted to make NEW follow
delta = torch.zeros(768, device=dev, requires_grad=True); opt = torch.optim.Adam([delta], lr=0.5)
POS = {}
def add(mo, i, o):
    o = o.clone(); o[0, POS["p"]] += delta; return o
nid = tk(NEW).input_ids[0]; log = []
for step in range(40):
    loss = 0
    for pf in PREFIX:
        t = pf + PROMPT; ids = tk(t, return_tensors="pt").input_ids.to(dev); POS["p"] = subj_last(t)
        h = mlp.register_forward_hook(add); z = m(ids).logits[0, -1]; h.remove(); loss = loss - z.log_softmax(-1)[nid]
    loss = loss / len(PREFIX) + 1e-3 * delta.norm() ** 2
    opt.zero_grad(); loss.backward(); opt.step(); log.append(round(float(loss), 4))
# rank-one update: Wd' = Wd + (C^-1 k) d^T / (k . C^-1 k), so that k @ Wd' = k @ Wd + d
with torch.no_grad():
    ck = torch.linalg.solve(Cm, k); upd = torch.outer(ck, delta.detach()) / (k @ ck)
    Wd += upd
after = {k_: probs(t) for k_, t in TESTS.items()}
out = dict(model="GPT-2 small (openai-community/gpt2)", layer=LAY + 1, subject=SUBJ, new=NEW, old=OLD, fit_loss=log[::5] + [log[-1]], delta_norm=round(float(delta.norm()), 3),
           update_norm=round(float(upd.norm()), 4), weight_norm=round(float((Wd - upd).norm()), 2), key_tokens=n, tests=TESTS, before=before, after=after)
json.dump(out, open(os.path.join(H, "out/edit_gpt2.json"), "w"), indent=1); print(json.dumps(dict(before=before, after=after), indent=0))

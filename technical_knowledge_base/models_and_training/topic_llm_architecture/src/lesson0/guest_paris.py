"""guest_paris.py: where does the guest's answer stand after 20 of 24 blocks when read through the fitted translator? -> out/guest_paris.json.
The translators are the ones of run_guest.py (same fit: 396,800 tokens of children's stories), fitted again for blocks 0, 12, 16, 20, 22.
sh gpu1.sh arch-l0 <llm_training venv>/bin/python guest_paris.py"""
import json, os, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../topic_llm_training_and_post_training/src/world")); sys.path.insert(0, H)
import common as C, lens
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tk = AutoTokenizer.from_pretrained(N, revision=REV); m = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32).cuda().eval()
W = m.lm_head.weight; norm = m.model.norm; keep = {}
m.model.layers[-1].register_forward_hook(lambda mo, i, o: keep.__setitem__("h", o[0] if isinstance(o, tuple) else o))  # before the last norm
def streams(x):
    hs = m(x, output_hidden_states=True, logits_to_keep=1).hidden_states
    return list(hs[:-1]) + [keep["h"]]
FACTS = [("The capital of France is", " Paris"), ("The Eiffel Tower is located in the city of", " Paris"), ("The capital of Japan is", " Tokyo"), ("The opposite of hot is", " cold"),
         ("The chemical symbol for gold is", " Au"), ("The language spoken in Brazil is", " Portuguese"), ("The largest planet in the solar system is", " Jupiter"),
         ("The dog wanted the ball, so Tim threw the", " ball"), ("The dog wanted the bone, so Tim threw the", " bone")]
def windows(name, a, n, T=257):
    v = C.load_bin(name); txt = C.decode(v[a:a + n * 420].astype("int64").tolist(), show_special=False)
    i = tk(txt).input_ids[:n * T]; return torch.tensor(i[:len(i) // T * T]).view(-1, T).cuda()
fit = windows("train", 0, 1600); DEP = (0, 12, 16, 18, 20, 21, 22); R = None
for b in fit.split(16):
    h = streams(b[:, :-1]); h = [h[d][:, 8:].reshape(-1, h[d].shape[-1]).float() for d in DEP] + [h[-1][:, 8:].reshape(-1, h[-1].shape[-1]).float()]
    R = R or [lens.Ridge(h[0].shape[-1], "cuda") for _ in DEP]; y = norm(h[-1])
    for r, x in zip(R, h): r.add(x, y)
M = [r.solve() for r in R]; out = []
for s, a in FACTS:
    x = torch.tensor([tk(s).input_ids]).cuda(); t = tk(a).input_ids[0]; h = streams(x); row = {}
    for d, m_ in zip(DEP, M):
        z = (h[d][0, -1].float() @ m_[:-1] + m_[-1]) @ W.T; row[d] = [int((z > z[t]).sum()) + 1, tk.decode([int(z.argmax())])]
    out.append(dict(text=s, answer=a, translated=row)); print(s, a, row)
json.dump(out, open(os.path.join(H, "out/guest_paris.json"), "w"), indent=0, ensure_ascii=False)

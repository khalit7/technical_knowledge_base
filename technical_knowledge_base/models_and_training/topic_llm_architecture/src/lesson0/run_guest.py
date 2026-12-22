"""run_guest.py: the same reading on the guest, Qwen2.5-0.5B-Instruct (24 layers, width 896) -> out/guest.json.
Same stories as robin (TinyStories, re-cut by Qwen's tokenizer). float32, one RTX 5090."""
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
out = dict(model=N, revision=REV, torch=torch.__version__, layers=len(m.model.layers), rows=W.shape[0], facts=[])
for s, a in FACTS:
    x = torch.tensor([tk(s).input_ids]).cuda(); t = tk(a).input_ids; assert len(t) == 1; t = t[0]; L = []
    for h in streams(x):
        z = norm(h[0, -1]) @ W.T; q = z.softmax(-1); L.append(dict(top=tk.decode([int(z.argmax())]), rank=int((z > z[t]).sum()) + 1, p=round(float(q[t]), 5)))
    q = (norm(keep["h"][0, -1]) @ W.T).softmax(-1).topk(5)
    out["facts"].append(dict(text=s, answer=a, tokens=len(x[0]), top=[[tk.decode([int(i)]), round(float(v), 4)] for v, i in zip(*q)], lens=L))
    print(s, "->", out["facts"][-1]["top"][:3], [l["rank"] for l in L], [l["top"] for l in L][-8:])
def windows(name, a, n, T=257):
    v = C.load_bin(name); txt = C.decode(v[a:a + n * 420].astype("int64").tolist(), show_special=False)
    i = tk(txt).input_ids[:n * T]; return torch.tensor(i[:len(i) // T * T]).view(-1, T).cuda()
fit, test = windows("train", 0, 1600), windows("val", 0, 200); print(fit.shape, test.shape)
out["lens_study"] = lens.study(streams, norm, W, fit.split(16), test.split(10))
json.dump(out, open(os.path.join(H, "out/guest.json"), "w"), indent=1, ensure_ascii=False)
for i, d in enumerate(out["lens_study"]["depths"]): print(i, {k: round(v, 3) for k, v in d.items()})

"""examples.py: the worked examples on the page (CPU): magpie's and GPT-2 small's next-token guesses on one prompt each.
writes out/examples.json"""
import json, os, sys
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "4"
import torch
torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cm import CM
import data
from tokenizers import Tokenizer
T = Tokenizer.from_file(os.path.join(HERE, "..", "..", "..", "src", "world", "magpie", "tokenizer.json"))
P, names = data.magpie_prompts()
M0 = json.load(open(os.path.join(HERE, "out", "magpie_s0.json")))
ex = P[M0["half_B"][0]]
out = dict(magpie=dict(text=ex["text"], io=ex["io"], s=ex["s"], held_template=ex["held_template"], held_names=ex["held_names"], runs={}))
def top(lg, dec, k=5):
    p = lg.softmax(-1); v, i = p.topk(k); return [[dec(int(j)), round(float(x), 4)] for x, j in zip(v, i)]
for seed in (0, 1, 2):
    for step in ("final", 0):
        m = CM.magpie(seed, step=step, dev="cpu")
        with torch.no_grad(): lg = m.run(torch.tensor([ex["ids"]]), end=torch.tensor([ex["END"]]))["logits"][0].float()
        p = lg.softmax(-1)
        out["magpie"]["runs"][f"s{seed}_{step}"] = dict(ld=float(lg[ex["io_tok"]] - lg[ex["s_tok"]]), p_io=float(p[ex["io_tok"]]),
                                                       p_s=float(p[ex["s_tok"]]), top=top(lg, lambda j: T.decode([j])))
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("openai-community/gpt2", revision="607a30d783dfa663caf39e06633721c8d4cfcd7e", local_files_only=True)
g = CM.gpt2(dev="cpu")
text = "When Mary and John went to the store, John gave a drink to"
ids = tok.encode(text)
with torch.no_grad(): lg = g.run(torch.tensor([ids]), end=torch.tensor([len(ids) - 1]))["logits"][0].float()
io, s = tok.encode(" Mary")[0], tok.encode(" John")[0]; p = lg.softmax(-1)
out["gpt2"] = dict(text=text, tokens=[tok.decode([i]) for i in ids], ld=float(lg[io] - lg[s]), p_io=float(p[io]), p_s=float(p[s]), top=top(lg, lambda j: tok.decode([j])))
json.dump(out, open(os.path.join(HERE, "out", "examples.json"), "w"), indent=1); print(json.dumps(out, indent=1))

# l7_pythia_sep.py: the Pythia separator check (second copy with and without <|endoftext|> in front). Output out/pythia_sep.json.
"""Pythia-70M: does induction weaken between step 5,000 and 33,000 even WITH a leading <|endoftext|>? 200 sequences of
50 random ids (1,000..49,999, seed 0) shown twice; first/second-copy loss and best prefix score, with and without it."""
import json, os, torch
from transformers import AutoModelForCausalLM
torch.set_num_threads(2)
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_interpretability/src/world")
M = json.load(open(os.path.join(W, "out", "models.json"))); out = {}
g = torch.Generator().manual_seed(0); r = torch.randint(1000, 50000, (200, 50), generator=g)
for st in (5000, 33000, 143000):
    sha = M[f"EleutherAI/pythia-70m@step{st}"]["sha"]
    m = AutoModelForCausalLM.from_pretrained("EleutherAI/pythia-70m", revision=sha, dtype=torch.float32, attn_implementation="eager").eval()
    for bos in (False, True):
        x = torch.cat([r, r], 1); o = 0
        if bos: x = torch.cat([torch.zeros(200, 1, dtype=torch.long), x], 1); o = 1
        with torch.no_grad(): res = m(x, output_attentions=True)
        lp = res.logits.float().log_softmax(-1)[:, :-1].gather(-1, x[:, 1:, None])[..., 0]
        first, second = -lp[:, o:o + 49].mean().item(), -lp[:, o + 50:].mean().item()
        q = torch.arange(o + 51, o + 100); k = q - 50 + 1
        best = max(a[:, :, q, k].mean((0, 2)).max().item() for a in res.attentions)
        key = f"step{st}_{'start' if bos else 'nostart'}"; out[key] = dict(first=round(first, 2), second=round(second, 2), gap=round(first - second, 2), best_prefix=round(best, 3))
        print(key, out[key], flush=True)
json.dump(out, open(os.path.expanduser("~/kb_data/interp/l7/pythia/pythia_sep.json"), "w"), indent=1)

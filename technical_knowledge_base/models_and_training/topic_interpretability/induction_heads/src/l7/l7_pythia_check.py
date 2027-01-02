"""l7_pythia_check.py: why the world's smoke test saw Pythia-70M's copying gap fall to 2.95 nats at step 33,000 while
l7_pythia.py measures about 10. The two differ in two ways: the world's sequences have no <|endoftext|> in front and draw
tokens from ids 1,000..49,999; ours start with <|endoftext|> and draw from 1,000..19,999. Each combination, 200 sequences
of 50 tokens shown twice (seed 0), at steps 33,000 and 143,000. CPU, 2 threads. -> ~/kb_data/interp/l7/pythia/check.json"""
import json, os, torch
from transformers import AutoModelForCausalLM
torch.set_num_threads(2)
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world"))
M = json.load(open(os.path.join(W, "out", "models.json"))); out = {}
for st in (33000, 143000):
    sha = M[f"EleutherAI/pythia-70m@step{st}"]["sha"]
    m = AutoModelForCausalLM.from_pretrained("EleutherAI/pythia-70m", revision=sha, dtype=torch.float32).eval()
    for hi in (50000, 20000):
        g = torch.Generator().manual_seed(0); r = torch.randint(1000, hi, (200, 50), generator=g)
        for bos in (False, True):
            x = torch.cat([r, r], 1); o = 0
            if bos: x = torch.cat([torch.zeros(200, 1, dtype=torch.long), x], 1); o = 1
            with torch.no_grad(): lp = m(x).logits.float().log_softmax(-1)[:, :-1].gather(-1, x[:, 1:, None])[..., 0]
            first, second = -lp[:, o:o + 49].mean().item(), -lp[:, o + 50:].mean().item()
            out[f"step{st}_ids<{hi}_{'start' if bos else 'nostart'}"] = round(first - second, 2)
            print(st, hi, bos, round(first - second, 2), flush=True)
json.dump(out, open(os.path.expanduser("~/kb_data/interp/l7/pythia/check.json"), "w"), indent=1)

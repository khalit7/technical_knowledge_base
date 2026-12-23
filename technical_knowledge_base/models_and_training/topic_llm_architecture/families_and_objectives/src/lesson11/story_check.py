"""story_check.py (review round 4): why the causal wren scores 58% on the fill test and 62% on the continue test. Its next-token
top-1, mean of the three causal runs, at the fill test's places (64 to 191) and the continue test's (128 to 255), over all 2,048
held-out stories and over the continue test's first 64. CPU, 4 threads.  python story_check.py -> out/story_check.json"""
import json, os, sys, numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as W
torch.set_num_threads(4); C, T, V = W.C, W.T, W.V
va = C.load_bin("val"); win = np.stack([va[i * T:i * T + T + 1].astype(np.int64) for i in range(2048)])
cfg = W.GPTConfig(vocab_size=V, ctx=T, **C.LADDER["wren"]); res = []
for s in range(3):
    m = W.GPT(cfg); m.load_state_dict(torch.load(os.path.join(W.BIG, f"clm_s{s}.pt"), map_location="cpu", weights_only=True)["model"]); m.eval(); hits = []
    with torch.no_grad():
        for b in range(0, 2048, 64):
            x = torch.from_numpy(win[b:b + 64]); lg = m.lm_head(W.stream(m, x[:, :-1])[1]); hits.append((lg.argmax(-1) == x[:, 1:]).numpy())
    h = np.concatenate(hits)                                  # h[:, i]: the guess made at place i for the token at i + 1
    res.append(dict(all_fill=h[:, 63:191].mean(), all_cont=h[:, 127:255].mean(), first64_fill=h[:64, 63:191].mean(), first64_cont=h[:64, 127:255].mean()))
out = {k: float(np.mean([r[k] for r in res])) for k in res[0]}
json.dump(out, open(os.path.join(H, "out/story_check.json"), "w"), indent=1); print(out)

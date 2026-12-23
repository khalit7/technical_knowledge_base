"""t5_layout.py (added in review round 1, 2026-12-22): the encoder-decoder asked to fill one hidden token in the layout it trained on.
judge.py's one-gap test puts sentinel 0 at place 64..191 of a 256-token input; in training the input is always 231 tokens long
(place rows 231..255 never trained) and sentinel 0 is the first hole, near the start. Here: the same 2,048 held-out texts and the
same gaps as judge.py, but the encoder reads 17 tokens before the gap, the sentinel, and at most 213 tokens after it (82 to
231 tokens in all, so no untrained place row is used).
CPU, 4 threads.  python t5_layout.py  ->  out/t5_layout/t5_layout.json"""
import json, os, sys, numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as W
torch.set_num_threads(4); C = W.C; T, V = W.T, W.V; NW = 2048
cfg = W.GPTConfig(vocab_size=V, ctx=T, **C.LADDER["wren"])
va = C.load_bin("val"); win = torch.from_numpy(np.stack([va[i * T:i * T + T].astype(np.int64) for i in range(NW)]))
P = np.random.default_rng(11).integers(64, 192, NW); ans = win[torch.arange(NW), torch.from_numpy(P)]
out = {}
for tag in ["t5_s0", "t5_s1", "t5_s2", "t5_x4_s0", "t5_x4_s1", "t5_x4_s2"]:
    m = W.EncDec(cfg); m.load_state_dict(torch.load(os.path.join(W.BIG, tag + ".pt"), map_location="cpu", weights_only=True)["model"]); m.eval()
    src = [torch.cat([x[p - 17:p], torch.tensor([W.SENT0]), x[p + 1:p + 214]]) for x, p in zip(win, P)]
    hit = []
    with torch.no_grad():
        for L in sorted({len(s) for s in src}):                     # batch the inputs of one length together
            idx = [i for i, s in enumerate(src) if len(s) == L]; s = torch.stack([src[i] for i in idx])
            lg = m.decode(m.encode(s), torch.tensor([[C.EOT, W.SENT0]] * len(idx)))[:, 1]
            hit.append(lg.argmax(-1) == ans[idx])
    out[tag] = torch.cat(hit).float().mean().item(); print(tag, round(out[tag], 4), flush=True)
os.makedirs(os.path.join(H, "out/t5_layout"), exist_ok=True); json.dump(out, open(os.path.join(H, "out/t5_layout/t5_layout.json"), "w"), indent=1)

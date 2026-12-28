"""Lesson 5: how much of each repeated page can a trained sparrow recite?
For every page of the five groups (l5_memo_build.py): give the saved model <|endoftext|> plus the page's first 32 tokens,
let it write 50 tokens greedily (always the most likely next token), and compare them with the page's next 50 tokens.
  verbatim: all 50 written tokens equal the page's (Lee et al.'s memorization test; prompt 32, greedy 50 here)
  matched : how many of the 50 equal the page's before the first difference
Also bits per byte of each group's whole pages (the model's loss on them, in bits, over their UTF-8 bytes).
Writes $DC_WORLD/runs/<run>/memo.json. usage (world venv, card 1 under the gpu1 lock, or --cpu):
  DC_WORLD=~/kb_data/data/l5/w python l5_memo_eval.py <run name> [--cpu]"""
import os, sys, json, math
import numpy as np, torch, torch.nn.functional as F
WSRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"); sys.path.insert(0, WSRC)
import world, tokenizer as TK
from sparrow import Sparrow, SparrowConfig
run = sys.argv[1]; dev = "cpu" if "--cpu" in sys.argv else "cuda"
LIMIT = int(os.environ.get("L5_LIMIT", 0))          # > 0: a quick code test on the first LIMIT pages of each group
P, G = 32, 50
src = os.path.expanduser("~/kb_data/data/world/tok/first_wet")
data = np.memmap(src + ".bin", dtype=np.uint16, mode="r"); starts = np.fromfile(src + ".idx", dtype=np.int64)
can = np.load(world.path("canaries.npz"))
model = Sparrow(SparrowConfig(layers=10, width=640, heads=10))
sd = torch.load(world.path("runs", run, "model.pt"), map_location="cpu")
model.load_state_dict({k: v.float() for k, v in sd.items()}); model.to(dev).eval()
tk = TK.load(); out = {"run": run, "prompt": P, "generate": G, "groups": {}, "examples": {}}
with torch.no_grad():
    for g in ["G0", "G1", "G10", "G30", "G100"]:
        docs = [np.asarray(data[starts[d]:starts[d + 1]], dtype=np.int64) for d in (can[g][:LIMIT] if LIMIT else can[g])]   # each ends with <|endoftext|>
        x = torch.tensor(np.stack([np.concatenate([[0], d[:P]]) for d in docs]), device=dev)
        for _ in range(G):
            with torch.autocast(dev, torch.bfloat16, enabled=dev == "cuda"):
                nxt = model(x)[:, -1].float().argmax(-1, keepdim=True)
            x = torch.cat([x, nxt], 1)
        gen = x[:, 1 + P:].cpu().numpy(); truth = np.stack([d[P:P + G] for d in docs])
        eq = gen == truth; matched = np.where(eq.all(1), G, eq.argmin(1))
        bits = nbytes = 0.0
        for d in docs:
            t = torch.tensor(np.concatenate([[0], d[:-1]]), device=dev)[None]
            with torch.autocast(dev, torch.bfloat16, enabled=dev == "cuda"):
                logits = model(t).float()
            bits += F.cross_entropy(logits[0], t.new_tensor(d), reduction="sum").item() / math.log(2)
            nbytes += len(tk.decode(d[:-1].tolist()).encode())
        out["groups"][g] = {"pages": len(docs), "verbatim": int(eq.all(1).sum()), "verbatim_rate": float(eq.all(1).mean()),
                            "matched_mean": float(matched.mean()), "token_match": float(eq.mean()), "bpb": bits / nbytes,
                            "matched": matched.tolist()}
        out["examples"][g] = [{"doc": int(can[g + "_doc"][i]), "prompt": tk.decode(docs[i][:P].tolist()),
                               "truth": tk.decode(truth[i].tolist()), "wrote": tk.decode(gen[i].tolist()), "matched": int(matched[i])}
                              for i in range(len(docs))]
        print(g, {k: v for k, v in out["groups"][g].items() if k != "matched"}, flush=True)
json.dump(out, open(world.path("runs", run, "memo_test.json" if LIMIT else "memo.json"), "w"), indent=1)

"""l7_pythia.py: the same measurements on Pythia 70M, 160M and 410M at their 16 cached training checkpoints (the world's
out/models.json pins each checkpoint's commit). Usage: python l7_pythia.py <device> [70m 160m 410m]
-> ~/kb_data/interp/l7/pythia/<size>.json. Per checkpoint:
  prefix       every head's prefix-matching score on 50 sequences: <|endoftext|> + 50 random tokens (ids 1,000..19,999,
               leaving out the most and least common) + the same 50 (seed 7).
  gap          loss on the first copy minus loss on the second copy (tokens 2..50 of each copy), nats.
  icl          Olsson et al.'s score as they define it: loss on token 500 minus loss on token 50, on 400 rows of 512
               tokens at random places in English Wikipedia (20231101.en, first shard: articles joined with
               <|endoftext|>), float32."""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world"))
BIG = os.path.expanduser("~/kb_data/interp/l7"); torch.set_num_threads(8)
dev = sys.argv[1]; sizes = sys.argv[2:] or ["70m", "160m", "410m"]
MODELS = json.load(open(os.path.join(WORLD, "out", "models.json")))

def wiki_rows(tk, n=400, L=512, seed=3):
    p = os.path.join(BIG, "pythia", "wiki_rows.pt")
    if os.path.exists(p): return torch.load(p)
    import pyarrow.parquet as pq, glob
    f = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--wikimedia--wikipedia/snapshots/*/20231101.en/train-00000-of-00041.parquet")))[0]
    texts = pq.read_table(f, columns=["text"]).column("text").to_pylist()[:3000]
    ids = []
    for t in texts: ids += tk(t)["input_ids"] + [0]
    v = np.array(ids); o = np.random.default_rng(seed).integers(0, len(v) - L, n)
    rows = torch.from_numpy(np.stack([v[i:i + L] for i in o]).astype(np.int64)); torch.save(rows, p); return rows

g = torch.Generator().manual_seed(7); R = torch.randint(1000, 20000, (50, 50), generator=g)
X = torch.cat([torch.zeros(50, 1, dtype=torch.long), R, R], 1)
q = torch.arange(52, 101); k = q - 50 + 1          # r[j] in copy 2 (positions 51..100) -> the token after r[j] in copy 1
for size in sizes:
    repo = f"EleutherAI/pythia-{size}"; out = os.path.join(BIG, "pythia", f"{size}.json")
    res = json.load(open(out)) if os.path.exists(out) else {}
    cks = sorted([(int(v["branch"][4:]), v["sha"]) for kk, v in MODELS.items() if kk.startswith(repo + "@")])
    tk = AutoTokenizer.from_pretrained(repo, revision=cks[-1][1]); rows = wiki_rows(tk).to(dev)
    for st, sha in cks:
        if str(st) in res: continue
        m = AutoModelForCausalLM.from_pretrained(repo, revision=sha, dtype=torch.float32, attn_implementation="eager").to(dev).eval()
        with torch.no_grad():
            o = m(X.to(dev), output_attentions=True)
            pre = torch.stack([a[:, :, q, k].mean((0, 2)) for a in o.attentions]).cpu()
            lp = o.logits.float().log_softmax(-1)[:, :-1].gather(-1, X.to(dev)[:, 1:, None])[..., 0]
            first, second = -lp[:, 1:50].mean().item(), -lp[:, 51:100].mean().item()
            tot = torch.zeros(511)
            for i in range(0, rows.shape[0], 50):
                x = rows[i:i + 50]; lg = m(x).logits.float()
                tot += F.cross_entropy(lg[:, :-1].transpose(1, 2), x[:, 1:], reduction="none").sum(0).cpu()
            per = tot / rows.shape[0]
        res[str(st)] = dict(tokens=st * 2097152, prefix=[[round(v, 4) for v in r] for r in pre.tolist()], first=first, second=second,
                            gap=first - second, icl=(per[499] - per[49]).item(), per_pos=[round(v, 4) for v in per.tolist()])
        json.dump(res, open(out, "w"))
        print(size, st, "best %.3f n>0.3 %d gap %.2f icl %.3f" % (pre.max().item(), int((pre > 0.3).sum()), first - second, res[str(st)]["icl"]), flush=True)
        del m; torch.cuda.empty_cache()
print("done")

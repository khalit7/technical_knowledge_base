"""The lesson's worked instances, computed on the CPU with the saved sparrow trained on FineWeb rows (seed 0):
  1. bits per token of one C4 sentence (the first line of document 1281), and that sentence's bits per byte;
  2. two ARC-Easy questions (items 3 and 29) scored the way the world's eval.py scores it (probability of the right answer, accuracy);
  3. bits per byte on the whole C4 reference set, to check the formula against the world's evaluation (1.3797).
Float32 on the CPU here; the world's evaluation runs in bfloat16 on the GPU, so late digits can differ.
usage: nice -n 15 python worked_example.py [--full]   (world venv; $DC_WORLD or ~/kb_data/data/world) -> worked.json"""
import json, math, os, sys
W = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
REPO_WORLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "world")
sys.path.insert(0, REPO_WORLD)
import torch, pandas as pd
torch.set_num_threads(int(os.environ.get("THREADS", "4")))
import tokenizer as T
from sparrow import Sparrow, SparrowConfig

tok = T.load()
model = Sparrow(SparrowConfig(layers=10, width=640, heads=10))
sd = torch.load(os.path.join(W, "runs", "fineweb_s0", "model.pt"), map_location="cpu")
model.load_state_dict({k: v.float() for k, v in sd.items()}); model.eval()


@torch.inference_mode()
def logprobs(ids):
    """log-probability (nats) of each token ids[1:], given the tokens before it."""
    x = torch.tensor([ids])
    lp = torch.log_softmax(model(x[:, :-1]).float(), -1)[0]
    return lp.gather(-1, x[0, 1:, None])[:, 0].tolist()


out = {"model": "runs/fineweb_s0/model.pt (sparrow, 60,060,800 weights, FineWeb rows, seed 0, 160M tokens)"}

# 1. one C4 sentence
c4 = pd.read_parquet(os.path.join(W, "refs", "c4_domains.parquet")).reset_index(drop=True)
DOC = 1281
text = c4.text[DOC].split("\n")[0]
ids = [T.EOT] + tok.encode(text).ids
lp = logprobs(ids)
toks = [tok.decode([i]) for i in ids[1:]]
bits = [-v / math.log(2) for v in lp]
out["sentence"] = dict(doc=DOC, url_domain=c4.url[DOC].split("/")[2], text=text, bytes=len(text.encode()),
                       tokens=[[t, round(b, 2)] for t, b in zip(toks, bits)], total_bits=round(sum(bits), 1),
                       bpb=round(sum(bits) / len(text.encode()), 3))

# 2. two ARC-Easy questions, exactly as eval.py formats and scores them
arc = pd.read_parquet(os.path.join(W, "tests", "arc_easy.parquet")).reset_index(drop=True)
out["arc"] = []
for Q in (3, 29):
    r = arc.iloc[Q]
    ctx = f"Question: {r.question}\nAnswer:"
    ends = [" " + c for c in r.choices["text"]]
    right = list(r.choices["label"]).index(r.answerKey)
    rows = []
    for j, e in enumerate(ends):
        ci, ei = [T.EOT] + tok.encode(ctx).ids, tok.encode(e).ids
        l = sum(logprobs(ci + ei)[-len(ei):])
        rows.append(dict(ending=e, tokens=len(ei), chars=len(e), logprob=l, per_char=l / len(e), p=math.exp(l / len(e))))
    s = sum(x["p"] for x in rows)
    for x in rows: x["share"] = x["p"] / s
    top = max(range(len(rows)), key=lambda j: rows[j]["per_char"])
    out["arc"].append(dict(item=Q, id=r.id, context=ctx, right=right, top=top, acc=int(top == right), pc=round(rows[right]["share"], 4),
                      chance=1 / len(rows), rows=[{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in rows]))

# 3. the whole C4 set (slow on the CPU: about 830,000 tokens through the model)
if "--full" in sys.argv:
    nll, nbytes, ntok, ndocs = 0.0, 0, 0, 0
    for t in c4.text:
        ids = [T.EOT] + tok.encode(t).ids; nbytes += len(t.encode()); ndocs += 1; ntok += len(ids) - 1
        for st in range(0, len(ids) - 1, 1024):
            nll -= sum(logprobs(ids[st:st + 1025]))
    out["c4_full"] = dict(docs=ndocs, bytes=nbytes, tokens=ntok, nats=round(nll, 1), bits=round(nll / math.log(2), 1),
                          bpb=round(nll / math.log(2) / nbytes, 4), bits_per_token=round(nll / math.log(2) / ntok, 3),
                          bytes_per_token=round(nbytes / ntok, 3))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "worked.json" if "--full" not in sys.argv else "worked_full.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False)[:4000])

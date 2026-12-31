"""Per-item scores of one saved sparrow (runs/<name>/model.pt under $DC_WORLD) on ARC-Easy, scored exactly as the world's
eval.py scores it (per-character log-probability of each ending; acc = right ending highest; pc = the right ending's
share of the per-character probabilities), plus the bits per byte sparrow needs for each item's verbatim string
"Question: <q>\nAnswer: <a>" (what a copy in the training data would read). Writes runs/<name>/peritem.json.
usage: peritem.py <run name>   (card 1, inside the run's lock hold)"""
import sys, os, json, math
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import numpy as np, torch
import world, eval as E, tokenizer as T
from sparrow import Sparrow, SparrowConfig

name = sys.argv[1]; d = world.path("runs", name)
res = json.load(open(os.path.join(d, "result.json")))
cfg = SparrowConfig(**res["config"]); m = Sparrow(cfg)
m.load_state_dict({k: v.float() for k, v in torch.load(os.path.join(d, "model.pt"), map_location="cpu").items()}); m = m.cuda().eval()
b = E.Bench(tests=["arc_easy"], refs=[])
lps = b._logprobs(m, [r[0] for r in b.req])
per = {}
for (seq, n_end, chars, tname, k, j), (lp, g) in zip(b.req, lps):
    per.setdefault(k, {})[j] = (float(lp[-n_end:].sum()), chars)
right = b.meta["arc_easy"]["right"]; its = E.items("arc_easy"); tok = T.load()
strings = [c + e[r] for (c, e, r) in its]                 # "Question: q\nAnswer:" + " a"
seqs = [[T.EOT] + tok.encode(s).ids for s in strings]
bits = [-float(lp.sum()) / math.log(2) for lp, _ in b._logprobs(m, seqs)]
out = []
for k in sorted(per):
    s = np.array([per[k][j][0] / per[k][j][1] for j in sorted(per[k])]); p = np.exp(s - s.max())
    out.append(dict(k=k, acc=int(np.argmax(s) == right[k]), pc=float(p[right[k]] / p.sum()), score=[round(float(x), 4) for x in s],
                    bpb_string=bits[k] / len(strings[k].encode())))
json.dump(dict(run=name, acc=float(np.mean([o["acc"] for o in out])), items=out), open(os.path.join(d, "peritem.json"), "w"))
print(name, "arc_easy acc", np.mean([o["acc"] for o in out]))

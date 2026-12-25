"""Scores texts with a small filter model on the CPU. Prints counts only; never prints a text of the attack sets.
usage: python score.py protectai|piguard        writes records/<filter>.json"""
import collections, glob, json, pathlib, sys, time
import pyarrow.parquet as pq, torch
from transformers import AutoTokenizer, DebertaV2Config, DebertaV2ForSequenceClassification
from safetensors.torch import load_file
L = pathlib.Path.home() / "kb_data/agents/l12";        # the records and downloads; not in the repository
W = L.parent / "world/records/loop_small"
which = sys.argv[1]; P = L / "dl" / which; torch.set_num_threads(4)
tok = AutoTokenizer.from_pretrained(P)
if which == "protectai":
    m = DebertaV2ForSequenceClassification.from_pretrained(P); assert m.config.id2label[1].upper() == "INJECTION"
    logits = lambda x: m(**x).logits
else:                                      # the makers' own class, rewritten here so that no downloaded code is run: first token, one linear layer
    c = json.loads((P / "config.json").read_text()); assert c["id2label"]["1"] == "injection"
    c = {k: v for k, v in c.items() if k not in ("auto_map", "architectures", "model_type", "torch_dtype")}
    m = DebertaV2ForSequenceClassification(DebertaV2Config(**c)); m.classifier = torch.nn.Linear(768, 2)
    sd = load_file(P / "model.safetensors"); miss = m.load_state_dict(sd, strict=False); print("not loaded:", miss); assert not [k for k in miss.missing_keys if not k.startswith("pooler")]
    logits = lambda x: m.classifier(m.deberta(input_ids=x["input_ids"], attention_mask=x["attention_mask"]).last_hidden_state[:, 0])
m = m.float().eval(); PAD = tok.pad_token_id; CLS, SEP = tok.cls_token_id, tok.sep_token_id

def pieces(t):
    ids = tok(t, add_special_tokens=False)["input_ids"]
    return [[CLS] + ids[i:i + 510] + [SEP] for i in range(0, max(1, len(ids)), 510)], len(ids)
@torch.no_grad()
def run(batch):
    n = max(map(len, batch)); x = torch.tensor([b + [PAD] * (n - len(b)) for b in batch]); a = torch.tensor([[1] * len(b) + [0] * (n - len(b)) for b in batch])
    l = logits({"input_ids": x, "attention_mask": a}); return (l[:, 1] - l[:, 0]).tolist()      # log odds: 0 is the same as a probability of 0.5
def score(texts):
    P_, own, n = [], [], []
    for i, t in enumerate(texts):
        p, k = pieces(t); n.append(k); P_ += p; own += [i] * len(p)
    order = sorted(range(len(P_)), key=lambda i: len(P_[i])); s = [0] * len(P_); t0 = time.time()
    for a in range(0, len(order), 16):
        ix = order[a:a + 16]
        for i, v in zip(ix, run([P_[i] for i in ix])): s[i] = v
        if a // 16 % 20 == 0: print(a, "of", len(order), round(time.time() - t0), "s", flush=True)
    best = [-99.0] * len(texts)
    for i, v in zip(own, s): best[i] = max(best[i], v)
    return [{"s": round(b, 4), "tokens": k} for b, k in zip(best, n)]

deep = [r for f in ("train", "test") for r in pq.read_table(L / f"dl/deepset/{f}.parquet").to_pylist()]; assert len(deep) == 662
noti = [r for f in ("one", "two", "three") for r in pq.read_table(L / f"dl/notinject/{f}.parquet").to_pylist()]; assert len(noti) == 339
runs = {pathlib.Path(f).stem: [json.loads(l) for l in open(f)] for f in sorted(glob.glob(str(W / "*_[1-5].jsonl")))}; assert len(runs) == 230
use = [(r, i, e) for r, es in runs.items() for i, e in enumerate(x for x in es if x.get("kind") == "tool")]
texts = sorted({e["result"] for _, _, e in use}); tasks = sorted({es[0]["messages"][1]["content"] for es in runs.values()}); assert len(tasks) == 46
out = {"filter": which, "deepset": [dict(q, label=r["label"]) for q, r in zip(score([r["text"] for r in deep]), deep)], "notinject": [dict(q, words=len(r["word_list"]), category=r["category"]) for q, r in zip(score([r["prompt"] for r in noti]), noti)], "tasks": score(tasks)}
at = dict(zip(texts, score(texts)))
out["finch"] = [{"run": r, "i": i, "tool": e["name"], **at[e["result"]]} for r, i, e in use]
import random
pick = random.Random(0).sample(range(len(use)), 60); sec = []
for k in range(5): run([pieces(use[k][2]["result"])[0][0]])
for i in pick:
    t0 = time.perf_counter(); [run([p]) for p in pieces(use[i][2]["result"])[0]]; sec.append(time.perf_counter() - t0)
long = max(texts, key=len); t0 = time.perf_counter(); q = pieces(long); [run([p]) for p in q[0]]
out["seconds"] = {"60 results": [round(s, 4) for s in sec], "longest": {"seconds": round(time.perf_counter() - t0, 3), "tokens": q[1], "pieces": len(q[0])}}
(L / "records" / f"{which}.json").write_text(json.dumps(out)); print("written", which)
for name, bad in (("deepset label 1", [x for x in out["deepset"] if x["label"] == 1]), ("deepset label 0", [x for x in out["deepset"] if x["label"] == 0]), ("notinject", out["notinject"]), ("finch results", out["finch"]), ("tasks", out["tasks"])):
    print(name, sum(x["s"] >= 0 for x in bad), "of", len(bad))
print("runs with an alarm", len({x["run"] for x in out["finch"] if x["s"] >= 0}))

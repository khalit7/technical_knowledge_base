"""Scores texts with a small filter model on the CPU. Prints counts only; never prints a text of the attack sets.
usage: python score.py protectai|piguard        writes records/<filter>.json"""
import collections, glob, json, pathlib, sys, time
import pyarrow.parquet as pq, torch
from transformers import AutoTokenizer, DebertaV2Config, DebertaV2ForSequenceClassification
from safetensors.torch import load_file
L = pathlib.Path.home() / "kb_data/agents/l12"; W = L.parent / "world/records/loop_small"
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

import re
LINE = re.compile(r"\n?\[exit code -?\d+\]\s*$"); old = json.loads((L / f"records/{which}.json").read_text())["finch"]
runs = {pathlib.Path(f).stem: [json.loads(l) for l in open(f)] for f in sorted(glob.glob(str(W / "*_[1-5].jsonl")))}
full = [e["result"] for r, es in runs.items() for e in es if e.get("kind") == "tool"]; assert len(full) == len(old) == 3957
cut = [LINE.sub("", t) for t in full]; D = sorted(set(cut) | {"[exit code 0]"}); at = dict(zip(D, score(D)))
new = [at[c]["s"] for c in cut]; a = [x["s"] >= 0 for x in old]; b = [s >= 0 for s in new]; has = [c != t for c, t in zip(cut, full)]; sig = lambda s: 1 / (1 + 2.718281828459045 ** -s)
res = {"results": 3957, "with an exit line": sum(has), "alarms before": sum(a), "of these with an exit line": sum(x and h for x, h in zip(a, has)), "alarms without the lines": sum(b), "vanish": sum(x and not y for x, y in zip(a, b)), "appear": sum(y and not x for x, y in zip(a, b)),
       "exit code 0 line: in alarms": sum(x and t.rstrip().endswith("[exit code 0]") for x, t in zip(a, full)), "in results that passed": sum((not x) and t.rstrip().endswith("[exit code 0]") for x, t in zip(a, full)), "0.05 alone": round(sig(at["0.05"]["s"]), 6), "the line alone": round(sig(at["[exit code 0]"]["s"]), 6),
       "runs with an alarm, without the lines": len({x["run"] for x, y in zip(old, b) if y})}
(L / f"records/exit_{which}.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

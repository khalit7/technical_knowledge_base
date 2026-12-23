"""A continuous metric on robin: how likely each checkpoint finds the reference, the gold story (CPU, about a minute).

For each checkpoint and each of the 200 held-out requests: the chat prompt "Words: a, b, c", then the gold story and
<|end|>; the mean negative log-likelihood per answer token (nats; the training course's answer-only loss), averaged
over the 200 stories, and per request (for paired comparisons). Writes out/robin_ll.json.
Run: OMP_NUM_THREADS=4 nice -n 15 <training course venv>/bin/python robin_ll.py
"""
import json, math, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world")))
import common as C

torch.set_num_threads(4)
gold = json.load(open(os.path.expanduser("~/kb_data/evaluation/l0/gold200.json")))
words = {}
for l in open(os.path.join(C.KB, "data/samples_robin-dpo.jsonl")):
    r = json.loads(l); words[r["prompt"]] = r["words"]
CK = {"robin-base": "robin-base", "robin-sft": "robin-sft", "robin-dpo": "robin-dpo", "robin-grpo": "robin-grpo",
      "no brake, step 100": "l12/beta0-s100", "no brake, step 400": "l12/beta0-s400"}
out = {}
for name, ck in CK.items():
    m = C.load(ck, device="cpu")
    per = []
    with torch.no_grad():
        for p in range(200):
            ids, mask = C.chat_example(words[p], gold[p])
            ids = ids[:C.CTX + 1]; mask = mask[:C.CTX]
            x = torch.tensor([ids[:-1]]); y = torch.tensor(ids[1:])
            lp = torch.log_softmax(m(x)[0][0].float(), -1)
            nll = -lp[torch.arange(len(y)), y]
            mk = torch.tensor(mask[:len(y)], dtype=torch.bool)
            per.append(nll[mk].mean().item())
    out[name] = {"mean": sum(per) / len(per), "per_request": per}
    print(name, round(out[name]["mean"], 4), flush=True)
json.dump(out, open(os.path.join(HERE, "out/robin_ll.json"), "w"))

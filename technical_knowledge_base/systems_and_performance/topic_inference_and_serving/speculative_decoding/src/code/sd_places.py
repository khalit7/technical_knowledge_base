"""sd_places.py: how often a drafter's guess survives at each place of the draft (section 6), and whether the EAGLE-3 head's
32,000-token vocabulary explains its low score on edit. CPU only, no new run: it reads what the servers already logged.

  cd src; ~/kb_data/inference/venv/bin/python code/sd_places.py        -> runs/sd_places.json

places: vLLM logs, every 10 seconds, the share of rounds that kept the guess at place 1, 2, ... k. The windows used are those
  that lie wholly inside one level (one user, chat or edit) of the k = 8 runs eagle_k8 and draft_k8 and, for lookup on edit, ngram_k4; the window in which the
  level changes and the ones at higher load are left out. Shares are weighted by rounds. `cond` = share at place i divided by
  share at place i - 1: the chance that an examined guess is kept, section 4's alpha, place by place.
vocab: which of the tokens of the edit texts (the prompts' text, typos included) and of the 7B's recorded answers are in the head's list (its t2d table).
"""
import glob, json, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.join(HERE, "..", "..", "..", "src", "world"); sys.path.insert(0, WORLD)
import serve_lib as S
LOG = os.path.expanduser("~/kb_data/inference/world/logs/srv_l10_%s.log")
WIN = {("eagle_k8", "chat"): ("08:24:11", "08:25:11"), ("eagle_k8", "edit"): ("08:25:31", "08:26:11"),
       ("ngram_k4", "edit"): ("00:56:42", "00:57:02"),
       ("draft_k8", "chat"): ("08:47:18", "08:48:28"), ("draft_k8", "edit"): ("08:48:48", "08:48:58")}
out = {"places": {}, "vocab": {}}
for (c, w), (a, b) in WIN.items():
    n, acc, k = 0, None, int(c[-1])
    for ln in open(LOG % c, errors="ignore"):
        if "Per-position" in ln and a <= ln.split("INFO ")[1][6:14] <= b:
            r = int(re.search(r"Drafted: (\d+)", ln)[1]) / k
            p = [float(x) for x in re.search(r"rate: ([\d., ]+), Avg", ln)[1].split(",")]
            acc = [x + r * y for x, y in zip(acc or [0] * k, p)]; n += r
    sh = [x / n for x in acc]
    tot = json.load(open(os.path.join(HERE, "..", "runs", f"sd_vllm_{c}.json")))["levels"][w + "_c1"]["spec"]
    out["places"][f"{c}_{w}"] = {"rounds": n, "rounds_in_level": tot["spec_drafts"], "share": sh, "cond": [sh[0]] + [y / x for x, y in zip(sh, sh[1:])],
                                 "tokens_per_pass": 1 + sum(sh), "tokens_per_pass_level": 1 + tot["spec_accepted_tokens"] / tot["spec_drafts"]}
f = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--thoughtworks--Qwen2.5-7B-Instruct-Eagle3/snapshots/*/model.safetensors"))[0]
with open(f, "rb") as h:
    m = struct.unpack("<Q", h.read(8))[0]; hd = json.loads(h.read(m)); o = hd["t2d"]["data_offsets"]; h.seek(8 + m + o[0]); t2d = h.read(o[1] - o[0])
cov = lambda ids: {"tokens": len(ids), "in_list": sum(t2d[i] for i in ids) / len(ids)}
tok = S.tokenizer()
G = json.load(open(os.path.join(HERE, "..", "runs", "sd_greedy.json")))
ed = [json.loads(l) for l in open(os.path.join(WORLD, "workloads", "edit.jsonl"))]
out["vocab"] = {"list": sum(t2d), "edit_prompts": cov([i for r in ed for i in tok(r["prompt"])["input_ids"]])}
for w, r in G["stories"].items():
    out["vocab"]["answer_" + w] = cov(r["out"])
json.dump(out, open(os.path.join(HERE, "..", "runs", "sd_places.json"), "w"), indent=1)
print(json.dumps(out, indent=None))

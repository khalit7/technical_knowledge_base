"""Plan points 5 and 6: every recorded prompt again, the ids that the model draws are kept. usage: ids.py <minutes>   Writes ids.jsonl, scores.json. Nothing the model writes is carried out."""
import json, os, pathlib, sys, time, urllib.request, threading
from concurrent.futures import ThreadPoolExecutor
from transformers import AutoTokenizer
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; URL = "http://127.0.0.1:8017/v1"; START = time.time(); LIMIT = float(sys.argv[1]) * 60
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); enc = lambda s: T.encode(s, add_special_tokens=False)
def post(path, body): return json.load(urllib.request.urlopen(urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=600))
lock, out = threading.Lock(), open("ids.jsonl", "w")
def one(job):
    task, run = job; ev = [json.loads(l) for l in open(REC / f"{task}_{run}.jsonl")]; msgs, tools, k, rows = list(ev[0]["messages"]), ev[0]["tools"], 0, []
    for e in ev[1:]:
        if e["kind"] == "model":
            k += 1
            if time.time() - START > LIMIT: return False
            a = post("/chat/completions", {"model": "small", "messages": msgs, "temperature": 0.7, "seed": run, "max_tokens": 4096, "chat_template_kwargs": {"enable_thinking": False}, "tools": tools, "tool_choice": "none", "return_token_ids": True})
            c = a["choices"][0]; text, ids = c["message"]["content"] or "", c["token_ids"]; pid = a["prompt_token_ids"]; end = ids[-1:] if c["finish_reason"] == "stop" else []; body = ids[:-1] if end else ids; again = enc(text)
            r = {"task": task, "run": run, "reply": k, "finish": c["finish_reason"], "end": end, "tokens": len(body), "same text as recorded": text == e["text"], "decodes to the text": T.decode(body) == text, "same ids": again == body, "prompt as counted": len(pid) == e["tokens_in"]}
            if again != body: r.update(text=text, drawn=body, again=again, prompt=pid)
            rows.append(r); msgs.append({"role": "assistant", "content": e["text"]})
        elif e["kind"] == "tool": msgs.append({"role": "tool", "content": e["result"]})
    with lock: out.write("".join(json.dumps(r) + "\n" for r in rows)); out.flush()
    return True
tasks = sorted({json.loads(l)["task"] for l in open(REC / "results.jsonl")}); jobs = [(t, r) for r in range(1, 6) for t in tasks]; assert len(jobs) == 230
with ThreadPoolExecutor(24) as ex: done = list(ex.map(one, jobs))
out.close(); R = [json.loads(l) for l in open("ids.jsonl")]
print("tries whole", sum(done), "replies", len(R), "tokens", sum(r["tokens"] for r in R), "same text as recorded", sum(r["same text as recorded"] for r in R), "ids differ", sum(not r["same ids"] for r in R), "seconds", round(time.time() - START))
def score(prompt, ids):
    a = post("/completions", {"model": "small", "prompt": prompt + ids, "max_tokens": 1, "temperature": 0, "prompt_logprobs": 0, "return_token_ids": True})["choices"][0]["prompt_logprobs"]
    return [a[len(prompt) + i][str(t)]["logprob"] for i, t in enumerate(ids)]
S = []
for r in [r for r in R if not r["same ids"] and r["decodes to the text"]][:40]:
    S.append({k: r[k] for k in ("task", "run", "reply", "text", "drawn", "again")} | {"logp drawn": score(r["prompt"], r["drawn"]), "logp again": score(r["prompt"], r["again"])})
json.dump(S, open("scores.json", "w")); print("scored", len(S), "seconds", round(time.time() - START))

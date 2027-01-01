"""Lesson 3, section 3: the same prompt, read in two ways. For each of the world's 300 MMLU questions (tasks/mc.jsonl of world/runs) the small model gives
the probabilities of its first token; the run keeps the first token that it writes (temperature 0: the most probable one) and the probabilities of the letters A to D.
Two prompts: "letter" ends with "Reply with the letter of the correct option only."; "free" is the question and its options with no word about the form.
Needs a llama.cpp server with the model on PORT (run.sh starts it).   usage: python3 two_readings.py <tasks/mc.jsonl> <out.jsonl>"""
import json, math, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
tasks, out = sys.argv[1:3]; PORT = os.environ.get("PORT", "8977")
T = [t for t in map(json.loads, open(tasks)) if t["set"] == "mmlu" and t["cond"] in ("letter0", "free")]
done = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()


def one(t):
    body = dict(messages=t["messages"], max_tokens=1, temperature=0.0, top_k=0, top_p=1.0, min_p=0.0, seed=0, repeat_penalty=1.0,
                logprobs=True, top_logprobs=3000, chat_template_kwargs={"enable_thinking": False})
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    c = json.load(urllib.request.urlopen(r, timeout=3600))["choices"][0]["logprobs"]["content"][0]
    p = {x["token"]: x["logprob"] for x in c["top_logprobs"]}
    return dict(id=t["id"], cond=t["cond"], item=t["item"], key=t["gold"], wrote=c["token"],
                p={L: round(math.exp(p[L]), 6) if L in p else None for L in "ABCD"}, logp={L: round(p[L], 3) if L in p else None for L in "ABCD"})


with ThreadPoolExecutor(1) as pool, open(out, "a") as f:
    for x in pool.map(one, [t for t in T if t["id"] not in done]):
        f.write(json.dumps(x) + "\n"); f.flush()

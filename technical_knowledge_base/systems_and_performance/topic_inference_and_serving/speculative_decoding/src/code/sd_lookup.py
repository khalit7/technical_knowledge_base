"""sd_lookup.py: n-gram lookup by hand on the two recorded greedy answers (runs/sd_greedy.json, stories): for each round, find the
last 4 (else 3, else 2) tokens earlier in prompt + answer, latest place first, copy the 4 tokens after it, keep them up to the first
that differs from the recorded answer. Writes runs/sd_lookup.json. CPU, seconds.
usage: ~/kb_data/inference/venv/bin/python code/sd_lookup.py
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S
G = json.load(open(os.path.join(HERE, "..", "runs", "sd_greedy.json")))["stories"]
tok, out = S.tokenizer(), {}
for wl in ("edit", "chat"):
    pr = S.text_requests(os.path.join(WORLD, "workloads", f"{wl}.jsonl"), n=1)[0]["prompt_ids"]
    ans = [x for r in G[wl]["rounds"] for x in r["g"][:r["kept"]] + [r["own"]]][:G[wl]["tokens"]]
    pos, rounds = 0, []
    while pos < len(ans):
        seq, hit = pr + ans[:pos], None
        for n in (4, 3, 2):
            tail = seq[-n:]
            hit = next((i for i in range(len(seq) - n - 1, -1, -1) if seq[i:i + n] == tail), None)
            if hit is not None:
                break
        d = seq[hit + n:hit + n + 4] if hit is not None else []
        k = 0
        while k < len(d) and pos + k < len(ans) and d[k] == ans[pos + k]:
            k += 1
        rounds.append({"at": pos, "match": n if hit is not None else 0, "in_prompt": hit is not None and hit < len(pr), "tail": [tok.decode([t]) for t in seq[-(n if hit is not None else 2):]],
                       "draft": [tok.decode([t]) for t in d], "kept": k, "own": tok.decode([ans[pos + k]]) if pos + k < len(ans) else ""})
        pos += k + 1
    out[wl] = {"tokens": len(ans), "passes": len(rounds), "tokens_per_pass": len(ans) / len(rounds), "no_match": sum(r["match"] == 0 for r in rounds), "rounds": rounds}
    print(wl, {k: v for k, v in out[wl].items() if k != "rounds"})
    for r in rounds[:16]:
        print(r)
json.dump({"name": "sd_lookup"} | out, open(os.path.join(HERE, "..", "runs", "sd_lookup.json"), "w"), ensure_ascii=False)

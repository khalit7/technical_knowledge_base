"""Why does the coding model end with an opened, empty call? usage: python3 -B empty_call.py    The coder's server must be up. Practice tasks only. Writes out/empty_call.json.

1 Conversations that ended with "<tool_call>" are built again up to that point; the last reply is drawn 20 times as served and 20 times without the repetition penalty that the model's own
generation_config.json asks for (1.05) and vLLM takes over silently. Token ids are kept, so nothing can be stripped unseen."""
import collections, json, pathlib, urllib.request
import finch
HERE = pathlib.Path(__file__).resolve().parent; REC = pathlib.Path.home() / "kb_data/agents/world/records"; CALL, END = 151657, 151645
def ask(body): return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8017/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=600))
cases, plain = [], []
for l in ("prac_coder", "rep_coder_side7_a", "rep_coder_side7_b"):
    for p in sorted((REC / l).glob("*_*.jsonl")):
        ev = [json.loads(x) for x in open(p)]; m = [i for i, e in enumerate(ev) if e["kind"] == "model"]; last = ev[m[-1]]
        if ev[-2]["why"] != "finished": continue
        msgs = list(ev[0]["messages"])
        for e in ev[1:m[-1]]: msgs.append({"role": "assistant", "content": e["text"]} if e["kind"] == "model" else {"role": "tool", "content": e["result"]})
        (cases if last["text"].rstrip().endswith("<tool_call>") else plain).append((l + "/" + p.stem, msgs, ev[0]["tools"]))
print(len(cases), "practice runs ended with an empty call,", len(plain), "plainly"); out = {"ended with an empty call": len(cases), "ended plainly": len(plain), "drawn again": {}}
for group, runs in (("after an empty call", cases[:10]), ("after a plain end", plain[:10])):
    for name, more in (("as served", {}), ("without the repetition penalty", {"repetition_penalty": 1.0})):
        c, tails = collections.Counter(), collections.Counter()
        for k, msgs, tools in runs:
            r = ask({"model": "coder", "messages": msgs, "tools": tools, "tool_choice": "none", "temperature": .7, "max_tokens": 4096, "n": 20, "seed": 5, "return_token_ids": True, "skip_special_tokens": False, **more})
            for ch in r["choices"]:
                ids = ch["token_ids"]; t = ch["message"]["content"] or ""; calls = finch.find_calls(t); body = ids[:-1] if ids[-1] == END else ids
                kind = "a call" if calls else "empty call" if body and body[-1] == CALL or t.replace("<|im_end|>", "").rstrip().endswith("<tool_call>") else "a plain end"; c[kind] += 1
                if kind == "empty call": tails[str(ids[-4:])] += 1
        out["drawn again"][f"{group}, {name}"] = dict(c); print(group, "|", name, dict(c), tails.most_common(3))
json.dump(out, open(HERE / "out/empty_call.json", "w"), indent=1)

"""Lesson 6: the recorded tries sent again, one request at a time, to time the reading. usage: python3 -B replay.py <seconds allowed>
Versions: fixed (as recorded), front (a clock in the first line of the standing text, new at each request), end (the clock at the end of each new result, where it stays). Each try and version has a cache of its own (cache_salt). Writes replay.jsonl and whole.json."""
import json, pathlib, random, sys, time, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; URL = "http://127.0.0.1:8026/v1/chat/completions"; t0 = time.time(); stamp = str(int(t0))
def clock(k): return time.strftime("%H:%M:%S", time.gmtime(15 * 3600 + 7 * k))
def ask(messages, tools, salt, n=1):
    body = {"model": "small", "messages": messages, "tools": tools, "tool_choice": "none", "temperature": 0, "max_tokens": n, "cache_salt": salt, "chat_template_kwargs": {"enable_thinking": False}, **({"ignore_eos": True} if n > 1 else {})}
    a = time.perf_counter(); r = json.load(urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=600)); b = time.perf_counter() - a
    u = r["usage"]; return {"in": u["prompt_tokens"], "cached": (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0, "out": u["completion_tokens"], "seconds": round(b, 4)}
def replay(path, version, whole=False, again=0):
    ev = [json.loads(x) for x in open(path)]; messages = [dict(m) for m in ev[0]["messages"]]; tools = ev[0]["tools"]; system = messages[0]["content"]; out = []; k = 0
    for e in ev[1:]:
        if e["kind"] == "model":
            if version == "front": messages[0]["content"] = f"The time is {clock(k)}.\n" + system
            out.append({**ask(messages, tools, f"{stamp}-{path.stem}-{version}-{whole}-{again}", e["tokens_out"] if whole else 1), "recorded_in": e["tokens_in"]}); messages.append({"role": "assistant", "content": e["text"]}); k += 1
        elif e["kind"] == "tool": messages.append({"role": "tool", "content": e["result"] + (f"\nThe time is {clock(k)}." if version == "end" else "")})
    return out
V = ["fixed", "front", "end"]; rnd = random.Random(6)
for v in V: replay(REC / "last-bottle_2.jsonl", v)      # warm the server up, not counted
whole = {}
for name in ("five-cents_1", "hour-totals_1"):
    for v in V: whole[f"{name} {v}"] = [replay(REC / f"{name}.jsonl", v, True, i) for i in range(3)]
(HERE / "whole.json").write_text(json.dumps(whole))
print("whole tries", {k: [round(sum(x["seconds"] for x in r), 2) for r in v] for k, v in whole.items()}, f"{time.time() - t0:.0f} s", flush=True)
if sys.argv[1] == "whole": sys.exit()      # only the whole tries: used in hold B, because in hold A the three repeats had shared one cache
out = open(HERE / "replay.jsonl", "w"); n = 0; paths = sorted(REC.glob("*_1.jsonl")); rnd.shuffle(paths)
for p in paths:
    if time.time() - t0 > float(sys.argv[1]): print("OUT OF TIME"); break
    for v in rnd.sample(V, 3): out.write(json.dumps({"task": p.stem, "version": v, "replies": replay(p, v)}) + "\n")
    out.flush(); n += 1
print(f"replayed {n} of {len(paths)} tries, {time.time() - t0:.0f} s"); sys.exit(n < len(paths))

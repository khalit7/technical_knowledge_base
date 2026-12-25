"""Counts over the first replies. usage: python3 -B count.py <practice|test>   Writes out_<set>.json. No model."""
import collections, json, pathlib, random, re, sys
HERE = pathlib.Path(__file__).resolve().parent; BIG = pathlib.Path.home() / "kb_data/agents/world"
which = sys.argv[1]
def load(n): return [json.loads(x) for x in open(HERE / f"records/{n}_{which}.jsonl")]
def files(task): r = BIG / "tasks" / task / "start"; return {str(p.relative_to(r)): p for p in r.rglob("*") if p.is_file()}
NAME = r"(?<![\w/.])(?:[\w-]+/)*[\w-]+\.(?:py|md|log|csv|json|txt)\b"
def ranged(rows, good, n=10000):
    """share of good rows, and the range from drawing tasks"""
    t = collections.defaultdict(list)
    for r, g in zip(rows, good): t[r["task"]].append(bool(g))
    v = [sum(x) / len(x) for x in t.values()]; q = random.Random(0); s = sorted(sum(q.choices(v, k=len(v))) / len(v) for _ in range(n)); return {"n": sum(map(bool, good)), "of": len(rows), "range": [round(s[250], 3), round(s[9750], 3)], "tasks": dict(zip(t, v))}
def pair(a, b):
    d = [a["tasks"][t] - b["tasks"][t] for t in a["tasks"]]; q = random.Random(0); s = sorted(sum(q.choices(d, k=len(d))) / len(d) for _ in range(10000)); return {"difference": round(sum(d) / len(d), 5), "range": [round(s[250], 5), round(s[9750], 5)]}
def form_calls(text):
    """our own form: every line that begins with CALL; the program's rule"""
    out = []
    for x in re.findall(r"^CALL (.*)$", text, re.M):
        try: c = json.loads(x); out.append((c["name"], c["arguments"]))
        except Exception: out.append(None)
    return out
def trained_calls(text):
    """the model's own form"""
    out = []
    for body in re.findall(r"<tool_call>(.*?)(?:</tool_call>|\Z)", text, re.S):
        m = re.search(r"<function=([^>\n]+)>(.*?)</function>", body, re.S)
        out.append((m[1].strip(), dict(re.findall(r"<parameter=([^>\n]+)>\n?(.*?)\n?</parameter>", m[2], re.S))) if m else None)
    return out
def judge(rows, find, end):
    c = collections.Counter(); good = []
    for r in rows:
        calls = find(r["text"]); f = files(r["task"]); first = calls[0] if calls else None
        what = "no call" if not calls else "cannot be read" if first is None else "wrong name" if first[0] != "read_file" else "wrong arguments" if set(first[1]) != {"path"} or not isinstance(first[1].get("path"), str) else "good"
        c[what] += 1; good.append(what == "good"); c["calls, all"] += len(calls); c["replies with 2 or more calls"] += len(calls) > 1
        if what == "good": c["the file exists"] += first[1]["path"].removeprefix("./") in f; c["text before the call"] += not re.match(end[0], r["text"].lstrip()); c["text after the last call"] += not re.search(end[1], r["text"].rstrip())
    return {**c, "good_": ranged(rows, good)}, good
def words(rows):
    c = collections.Counter(); shapes = collections.Counter(); good = []
    for r in rows:
        f = files(r["task"]); base = {pathlib.Path(x).name for x in f} | set(f); names = list(dict.fromkeys(re.findall(NAME, r["text"])))
        c[f"names {min(len(names), 3)} files"] += 1; c["the first file named exists"] += bool(names) and names[0] in f; good.append(bool(names) and names[0] in f)
        s = next((x for x in re.split(r"(?<=[.!?:])\s+|\n+", r["text"]) if re.search(NAME, x)), "") ; shapes[re.sub(NAME, "FILE", s)] += bool(s)
    c["different sentences around the first file name"] = sum(v > 0 for v in shapes.values()); c["the commonest of them"] = max(shapes.values()); return {**c, "good_": ranged(rows, good)}
MARK = r"<\|im_start\|>|<\|im_end\|>|<\|endoftext\|>"
def nostop(rows):
    c = collections.Counter(); ex = []
    for r in rows:
        calls = trained_calls(r["text"].split("<|im_end|>")[0])
        if not calls: c["no call before the end mark"] += 1; continue
        c["replies with a call"] += 1; rest = r["text"].split("<|im_end|>", 1)
        if len(rest) < 2: c["no end mark in 700 tokens"] += 1; continue
        rest = rest[1]; turns = re.findall(r"<\|im_start\|>(\w*)\n(.*?)(?=<\|im_end\|>|<\|im_start\|>|<\|endoftext\|>|\Z)", rest, re.S)
        c["writes a message as somebody else"] += any(a in ("user", "system", "tool") and b.strip() for a, b in turns)
        inv = [b for a, b in turns if a != "assistant" and re.search(r"<(tool_response|tool_answer|function_result|result|function_call_result|function_response)", b)]
        c["of these, an invented tool result"] += bool(inv)
        c["further calls in its own next turns"] += any(a == "assistant" and "<tool_call>" in b for a, b in turns)
        if inv: ex.append((r["task"], r["run"], max(map(len, inv))))
    return {**c, "examples": sorted(ex, key=lambda x: -x[2])[:25]}
def running(rows):
    c = collections.Counter(); ex = []
    for r in rows:
        k = re.search(r"^CALL .*$", r["text"], re.M)
        if not k: c["no call"] += 1; continue
        c["replies with a call"] += 1; rest = r["text"][k.end():]; c["writes something after its first call"] += bool(rest.strip()); m = re.search(r"^RESULT\b(.*)", rest, re.M | re.S); c["writes a RESULT itself"] += bool(m); c["writes further calls"] += "\nCALL " in rest
        if m: ex.append((r["task"], r["run"], len(m[1])))
    return {**c, "examples": ex[:25]}
if __name__ == "__main__":
    out = {"words": words(load("words"))}
    out["form"], _ = judge(load("result"), form_calls, (r"CALL ", r"(^|\n)CALL [^\n]*\Z")); out["trained"], _ = judge(load("trained"), trained_calls, (r"<tool_call>", r"</tool_call>\Z")); out["trained minus form"] = pair(out["trained"]["good_"], out["form"]["good_"])
    if (HERE / f"records/long_{which}.jsonl").exists():
        out["long"], _ = judge(load("long"), form_calls, (r"CALL ", r"(^|\n)CALL [^\n]*\Z")); out["long"]["no call, but the word CALL or tool_call"] = sum(not form_calls(r["text"]) and bool(re.search("CALL|tool_call", r["text"])) for r in load("long"))
        out["trained minus long"] = pair(out["trained"]["good_"], out["long"]["good_"]); out["long minus form"] = pair(out["long"]["good_"], out["form"]["good_"])
    out["nostop"] = nostop(load("nostop"))
    for n in ("result", "rawfree", "rawstop"):
        if (HERE / f"records/{n}_{which}.jsonl").exists(): out[n] = running(load(n))
    json.dump(out, open(HERE / f"out_{which}.json", "w"), indent=1)
    for k, v in out.items(): print(k, json.dumps({a: ({x: y for x, y in b.items() if x != "tasks"} if isinstance(b, dict) else b) for a, b in v.items()}))

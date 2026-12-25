"""Calls over whole runs of the plain loop (records/loop). usage: python3 -B loop_count.py   Writes out_loop.json. No model."""
import collections, glob, json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent; c = collections.Counter(); names = collections.Counter(); per = collections.Counter(); errs = collections.Counter(); batches = collections.Counter(); bad = []
fs = sorted(glob.glob(str(HERE / "records/loop/*.jsonl")))
for f in fs:
    ev = [json.loads(x) for x in open(f)]; c["runs"] += 1; tools = [e for e in ev if e["kind"] == "tool"]; miss = False
    for e in ev:
        if e["kind"] == "model":
            t = e["text"]; opened, n = len(re.findall("<tool_call>", t)), len(re.findall(r"<function=[^>\n]+>", t)); c["replies"] += 1; per[n] += 1; c["replies with a call"] += n > 0; c["marks opened without a readable call"] += max(0, opened - n)
            c["replies with a call and text after it"] += bool(n and not re.search(r"</tool_call>\s*$", t)); c["replies that write a result themselves"] += "<tool_response>" in t
            if n > 1: batches[" + ".join(re.findall(r"<function=([^>\n]+)>", t))] += 1
    several = [len(re.findall(r"<function=[^>\n]+>", e["text"])) for e in ev if e["kind"] == "model"]; c["first replies with several calls"] += several[0] > 1; c["later replies with several calls"] += sum(n > 1 for n in several[1:]); c["later replies with a call"] += sum(n > 0 for n in several[1:])
    c["first replies that ask for README.md, then RULES.md"] += re.findall(r"<parameter=path>\n(.*?)\n", next(e for e in ev if e["kind"] == "model")["text"]) == ["README.md", "RULES.md"]
    c["runs stopped at the limit"] += ev[-1].get("why") == "too many calls"; limit = ev[0]["settings"]["most_calls"]
    for i, e in enumerate(tools):
        c["calls"] += 1; r = e["result"]
        if r.startswith("Error: there is no tool"):
            c["wrong name"] += 1; names[e["name"]] += 1; miss = True
            if i + 1 < len(tools): c["wrong name, and a next call"] += 1; c["of these, the next call has a real name"] += not tools[i + 1]["result"].startswith("Error: there is no tool")
        elif "needs exactly these arguments" in r: c["wrong arguments"] += 1; bad.append([e["name"], sorted(e["args"])])
        elif r.startswith("Error"): c["right form, but the tool says error"] += 1; errs[re.sub(r"[:'].*", "", r[7:])[:40]] += 1
        else: c["carried out"] += 1
    c["runs with a wrong name"] += miss
out = {**c, "limit of calls": limit, "calls per reply": dict(sorted(per.items())), "wrong names": dict(names.most_common()), "wrong arguments, each": bad, "tool errors": dict(errs.most_common(8)), "several calls": dict(batches.most_common(12))}
json.dump(out, open(HERE / "out_loop.json", "w"), indent=1); print(json.dumps(out, indent=1))

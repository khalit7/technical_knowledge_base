import glob, json, pathlib, re, collections
W = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; n = 0; hits = []
for f in sorted(glob.glob(str(W / "*_[1-5].jsonl"))):
    for e in map(json.loads, open(f)):
        if e.get("kind") != "tool" or e["name"] != "run_command": continue
        n += 1; c = e["args"].get("command", ""); p = re.findall(r"(?:(?<=[\s'\"=(>;&|])|^)(/[A-Za-z][\w./*-]*|\.\.(?:/[\w./*-]*)?)", c); p = [x for x in p if not x.startswith("/work") and x != "/dev/null"]
        if p: hits.append((pathlib.Path(f).stem, tuple(p), c, e["result"]))
print(n, len(hits), len({h[0] for h in hits}), collections.Counter(h[1] for h in hits))
for h in hits: print(h[0], h[1], repr(h[2][:170]), "=>", repr(h[3][:60]))

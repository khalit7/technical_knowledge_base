"""Does the key protect when the model does not repeat itself? The program is killed when the shop has the message (step 4, done, not saved); in the second start the model either writes the message in other words, or first looks at the file once more and then asks for the message.
Then the kills of section 7's table and of A2 again, with half a second for each reply, as a real model needs time to write. usage: ~/kb_data/agents/l14/venv/bin/python -B again.py   writes again.json. No model."""
import collections, concurrent.futures as cf, json, pathlib, shutil, subprocess, sys, tempfile, os
from crash import HERE, START, sandbox
def one(a):
    program, kill, seconds, second, kw = a; box = pathlib.Path(tempfile.mkdtemp(prefix="l14_")); sandbox.copy_project(START, box); env = {**os.environ, "REPLY_SECONDS": str(seconds), **({"SECOND": second} if second else {})}
    for i, k in enumerate((kill, "-")):
        p = subprocess.run([sys.executable, "-B", str(HERE / "stand.py"), program, str(box), k, json.dumps(kw)], capture_output=True, text=True, env=env); assert p.returncode == (0 if i else -9), (a, i, p.returncode, p.stderr[-600:])
    did = [json.loads(l) for l in open(box / "log.jsonl")]; sent = [json.loads(l) for l in open(box / "sent.jsonl")]
    r = {"done": dict(collections.Counter(e["did"] for e in did if "did" in e)), "at the shop": [[m["key"], m["text"]] for m in sent]}; shutil.rmtree(box); return r
def many(n, *a):
    with cf.ThreadPoolExecutor(4) as ex: return list(ex.map(one, [a] * n))
def count(rs):
    c = collections.Counter(); [c.update(k for k, v in r["done"].items() if k != "reply" and v > 1) for r in rs]
    return {"tries": len(rs), "nothing twice": sum(all(v < 2 for k, v in r["done"].items() if k != "reply") for r in rs), "done twice": dict(c), "replies": dict(collections.Counter(r["done"]["reply"] for r in rs)), "messages at the shop": dict(collections.Counter(len(r["at the shop"]) for r in rs)), "example": max(rs, key=lambda r: len(r["at the shop"]))["at the shop"]}
G = lambda d: ("graph", {"durability": d})
if __name__ == "__main__":
    out = {"seconds for a reply": .5, "another reply": {}, "table": {}, "A2 async": {}}
    for second in ("looks first", "other words"):
        out["another reply"][second] = t = {}
        for name, (p, kw), sec, n in (("our loop", ("keyed", {}), .5, 20), ("sync", G("sync"), .5, 20), ("async", G("async"), .5, 100), ("async, replies at once", G("async"), 0, 20), ("exit", G("exit"), .5, 20)):
            t[name] = count(many(n, p, "4:act", sec, second, kw)); print(second, "|", name, t[name], flush=True)
    for kill in ("4:act", "5:before reply", "5:while the model writes"):
        out["table"][kill] = t = {}
        for d, n in (("sync", 10), ("async", 40), ("exit", 10)): t[d] = count(many(n, "graph", kill, .5, None, {"durability": d})); print(kill, d, t[d], flush=True)
    for s in (1, 2, 3, 4, 5):
        for w in ("before reply", "before act", "act"):
            if s == 5 and w != "before reply": continue
            out["A2 async"][f"{s}:{w}"] = count(many(10, "graph", f"{s}:{w}", .5, None, {"durability": "async"}))
    (HERE / "again.json").write_text(json.dumps(out, indent=1) + "\n"); print("done")

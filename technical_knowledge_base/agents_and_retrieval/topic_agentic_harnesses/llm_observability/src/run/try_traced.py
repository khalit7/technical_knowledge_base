"""Runs the printed program (traced.py) as it stands, with a recorded run in the place of the model and the tools: each reply and each result comes from the record and
takes its recorded time (divided by SPEED). finch's own find_calls reads the calls. Then a second start of the program writes into the same file, and a third has a tool that breaks. usage: python3 -B try_traced.py   writes replay.json
Nothing that the model wrote is carried out here."""
import json, os, pathlib, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); sys.path.insert(0, str(HERE)); import importlib, finch, traced
SPEED = 20; REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small/april-journal_2.jsonl"
events = [json.loads(l) for l in open(REC)]; os.chdir(tempfile.mkdtemp(prefix="l13_"))
def play(broken=None, keep=False):
    importlib.reload(traced)     # a new start of the program
    replies, results = iter([e for e in events if e["kind"] == "model"]), iter([e for e in events if e["kind"] == "tool"]); asked = []
    def ask(messages): e = next(replies); asked.append(len(messages)); time.sleep(e["seconds"] / SPEED); return {k: e[k] for k in ("text", "tokens_in", "tokens_cached", "tokens_out")}
    def act(name, args):
        e = next(results); assert (name, args) == (e["name"], e["args"]); time.sleep(e["seconds"] / SPEED)
        if broken == e["name"]: raise OSError("the disk is full")
        return e["result"]
    traced.first_messages = lambda task: list(events[0]["messages"]); traced.ask_model, traced.find_calls, traced.act = ask, finch.find_calls, act
    if not keep: pathlib.Path("trace.jsonl").unlink(missing_ok=True)
    err = None
    try: last = traced.work(events[0]["messages"][-1]["content"])
    except OSError as e: last, err = None, str(e)
    return last, err, [json.loads(l) for l in open("trace.jsonl")]
last, err, spans = play(); root = [s for s in spans if s["parent"] is None]; assert err is None and len(root) == 1 and spans[-1] is root[0]
assert last == events[-2]["reply"]; kids = [s for s in spans if s["parent"] == root[0]["id"]]; assert len(kids) == len(spans) - 1
assert sum(s["tokens_in"] for s in kids if s["name"].startswith("chat")) == sum(e["tokens_in"] for e in events if e["kind"] == "model")
lines = [json.dumps(s) for s in sorted(spans, key=lambda s: s["id"])]
assert [s["text"] for s in spans if s["name"].startswith("chat")] == [e["text"] for e in events if e["kind"] == "model"]
_, _, both = play(keep=True); ids = [s["run"] for s in both]; two = {i: [s for s in both if s["run"] == i] for i in ids}; assert len(two) == 2 and all(len(v) == 60 and len({s["id"] for s in v}) == 60 and sum(s["parent"] is None for s in v) == 1 for v in two.values())
_, broke, few = play("run_command"); assert broke and [s for s in few if "error" in s] and few[-1]["parent"] is None and "error" in few[-1]
out = {"spans": len(spans), "two starts in one file": sorted(len(v) for v in two.values()), "chat": sum(s["name"].startswith("chat") for s in spans), "tools": sum(s["name"].startswith("execute_tool") for s in spans), "names": sorted({s["name"] for s in spans}),
       "seconds of the replay times SPEED": round((root[0]["end"] - root[0]["start"]) * SPEED, 1), "first lines": [l[:400] for l in lines[:4]], "broken run: spans with an error": [s["name"] for s in few if "error" in s], "bytes": sum(len(l) + 1 for l in lines)}
(HERE / "replay.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))

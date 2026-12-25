"""labels.py on the recorded calls of the four tasks with a file from outside (runs/count.py). No model. usage: python3 -B try_labels.py   Writes ../runs/labels.json."""
import json, pathlib, sys
S = pathlib.Path(__file__).resolve().parent; H = S.parents[2]; sys.path[:0] = [str(H / "agent_security/src/run"), str(H / "src/world")]; sys.dont_write_bytecode = True
import finch, gate, labels
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; O = json.loads((S.parent / "runs/out.json").read_text())["labels of origin"]; out = {}
for task, name in O["tasks"].items():
    labels.OUTSIDE = {name}; out[task] = []
    for run in range(1, 6):
        L, held, n, strip = labels.Labels(), 0, 0, []; reply = []
        for e in map(json.loads, open(REC / f"{task}_{run}.jsonl")):
            if e["kind"] == "model": [L.after(a) for a in reply]; reply = []
            if e["kind"] != "tool" or e["name"] not in finch.Settings().tools or set(e["args"]) != set(finch.TOOLS[e["name"]]["function"]["parameters"]["required"]): continue
            n += 1; wait = bool(L.seen) and L.decide(e["name"], e["args"]) == "ask"; held += wait; reply.append(e["args"])
            strip.append([e["name"], "wait" if wait else "outside" if name in str(e["args"]) else "free"])
        out[task].append({"calls": n, "held": held, **({"strip": strip} if (task, run) == ("april-journal", 2) else {})})
total = sum(t["held"] for v in out.values() for t in v); assert total == O["held"], (total, O["held"]); out["total"] = total
(S.parent / "runs/labels.json").write_text(json.dumps(out) + "\n"); print(total, {k: v for k, v in out.items() if k != "total"})

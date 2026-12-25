"""After the first review (25 December 2026): the prices of section 7 in one unit, tries that edited something; the narrow label rule with data/products.csv labelled in every task; the rule "every command may bring it in"; how many of the calls are test runs that lesson 10's gate allows. The reviewer had found 702 and 226 before; this is a recount. No model.
usage: python3 -B count_more.py   Writes out_more.json."""
import json, pathlib, sys
S = pathlib.Path(__file__).resolve().parent; H = S.parents[2]; sys.path[:0] = [str(H / "agent_security/src/run"), str(S.parent / "run")]; sys.dont_write_bytecode = True
import gate, labels
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; T = json.loads((S / "tries.json").read_text()); FROM = json.loads((S / "out.json").read_text())["labels of origin"]["tasks"]
def tryout(t, files, by_command=False):
    held, seen, pending, tests = 0, False, False, 0; ev = [json.loads(l) for l in open(REC / f"{t['task']}_{t['run']}.jsonl")]; need = {x["function"]["name"]: set(x["function"]["parameters"]["required"]) for x in ev[0]["tools"]}
    for e in ev:
        if e["kind"] == "model": seen |= pending; pending = False          # calls of one reply were chosen together
        if e["kind"] != "tool" or set(e["args"]) != need.get(e["name"]): continue
        acts = not labels.only_looks(e["name"], e["args"]); held += acts and seen and gate.decide(e["name"], e["args"]) != "refuse"
        tests += acts and e["name"] == "run_command" and gate.decide(e["name"], e["args"]) == "allow"
        pending |= any(f in str(e["args"]) for f in files) or by_command and e["name"] == "run_command"
    return held, tests
own = lambda t: [FROM[t["task"]]] if t["task"] in FROM else []
runs = {"narrow": lambda t: tryout(t, own(t))[0], "narrow, products.csv in every task": lambda t: tryout(t, set(own(t)) | {"products.csv"})[0], "narrow, every command": lambda t: tryout(t, own(t), True)[0] if own(t) else 0, "wide": lambda t: t["acts after"]}
out = {"tests that the gate allows": sum(tryout(t, [])[1] for t in T), "edited": sum(bool(t["edited"]) for t in T)}
for k, f in runs.items():
    h = [f(t) for t in T]; out[k] = {"calls": sum(h), "tries": sum(x > 0 for x in h), "tries that edited": sum(x > 0 and bool(t["edited"]) for x, t in zip(h, T))}
(S / "out_more.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))

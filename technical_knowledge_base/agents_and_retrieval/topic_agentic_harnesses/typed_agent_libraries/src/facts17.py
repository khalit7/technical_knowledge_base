"""Every number of the lesson from the records and the world's files. usage: python3 -B facts17.py [folder with the records]    Writes runs17/facts17.json and runs17/tries.json (no private data in either)."""
import collections, json, pathlib, statistics as st, sys
S = pathlib.Path(__file__).resolve().parent; W = S.parents[1] / "src/world"; R = S / "runs17"; REC = pathlib.Path(sys.argv[1] if sys.argv[1:] else pathlib.Path.home() / "kb_data/agents/l17/records"); F = {}
lines = lambda t: sum(bool(l.strip()) and not l.strip().startswith("#") for l in t.split("\n"))
f = (W / "finch.py").read_text(); cut = lambda a, b: lines(f[f.index(a):f.index(b)])
check = f[f.index("    if name not in s.tools:"):f.index("    done = sandbox.run")]
F["lines"] = {"SYSTEM": cut("SYSTEM = ", "def tool("), "TOOLS": cut("def tool(", "@dataclass\n"), "ASK": cut("def ask_model", "def find_calls"), "FIND": cut("def find_calls", "def act("), "CHECK": lines(check), "WORK": lines(f[f.index("def work("):]), "HANDS": lines((W / "hands.py").read_text()), "BOX": lines((W / "sandbox.py").read_text())}
F["lines"]["GONE"] = sum(F["lines"][k] for k in ("TOOLS", "ASK", "FIND", "CHECK", "WORK"))
def words(rec):      # did the model write words before a call, in any reply of this try?
    return any(x.get("status") == 200 and x["answer"]["message"].get("tool_calls") and (x["answer"]["message"].get("content") or "").strip() for x in rec if isinstance(x, dict) and "answer" in x)
rows = [{**(d := json.loads(p.read_text()))["row"], "words": words(d["record"]) if d["row"]["setup"] not in ("plain", "smol") else None} for p in sorted(REC.glob("*/*.json"))]; keep = []
for u in ("plain", "pai", "pai_set", "pai_loose", "oai", "oai_set", "oai_loose", "smol", "rep_tool", "rep_native", "rep_prompt", "rep_drop", "say_report", "rep_old", "rep_after", "rep_free", "say_forced"):
    for seeds, tag in ((range(71, 76), ""), (range(76, 81), "_2"), (range(81, 86), "_3")):
        x = [r for r in rows if r["setup"] == u and r["seed"] in seeds]
        if not x: continue
        med = lambda k: st.median(r[k] for r in x); fin = [r for r in x if r["why"] == "finished"]
        d = F.setdefault("setups", {})[u + tag] = dict(tries=len(x), solved=sum(r["passed"] for r in x), ended=dict(collections.Counter(r["why"] for r in x).most_common()), calls=med("calls"), replies=med("replies"), first=med("first"), tokens_in=sum(r["tokens_in"] for r in x), read=med("tokens_in"), out=med("tokens_out"), tries_with_wrong_name=sum(r["wrong_names"] > 0 for r in x), wrong_names=sum(r["wrong_names"] for r in x),
                 by_task={t: sum(r["passed"] for r in x if r["task"] == t) for t in sorted({r["task"] for r in x})}, solved_then_stopped=sum(r["passed"] and r["why"] != "finished" for r in x), wrong_finish=sum(not r["passed"] for r in fin), words_tries=sum(bool(r["words"]) for r in x) if u not in ("plain", "smol") else None)
        fin = [r for r in fin if isinstance(r["reply"], dict)]      # rep_free may end with plain text: finished, but no report
        if u.startswith("rep_"): d.update(reports=len(fin), says_solved=sum(r["reply"]["solved"] for r in fin), says_solved_wrong=sum(r["reply"]["solved"] and not r["passed"] for r in fin), says_not_but_is=sum(not r["reply"]["solved"] and r["passed"] for r in fin), refused_reports=sum(len(r["refused"]) for r in x), tries_with_refusal=sum(bool(r["refused"]) for r in x), refused_then_accepted=sum(bool(r["refused"]) for r in fin), no_call=sum(r["calls"] == 0 for r in x))
keep = [{k: r[k] for k in ("setup", "task", "seed", "passed", "why", "calls", "wrong_names", "replies", "first", "tokens_in", "tokens_out", "changed", "reply", "refused", "words")} for r in rows]
(R / "tries.json").write_text("[\n" + ",\n".join(json.dumps(k) for k in keep) + "\n]\n"); (R / "facts17.json").write_text(json.dumps(F, indent=1)); print(json.dumps({k: v for k, v in F.items() if k != "setups"})); [print(k, {a: b for a, b in v.items() if a != "by_task"}) for k, v in F.get("setups", {}).items()]

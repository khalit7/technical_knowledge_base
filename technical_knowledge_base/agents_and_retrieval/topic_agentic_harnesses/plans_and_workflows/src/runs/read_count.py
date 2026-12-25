"""Two counts for the text from records/small (seeds 21 to 25): path tries that had opened every file to be changed; to-do tries whose first plan came after the first change. usage: python3 -B read_count.py <records folder>   writes read_out.json"""
import json, pathlib, sys
R = pathlib.Path(sys.argv[1]); H = pathlib.Path(__file__).resolve().parent; W = {t["name"]: t["files_to_change"] for t in json.loads((pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world/out/tasks.json").read_text())}
o = {"unsolved": 0, "unsolved, all read": 0, "first plan after the first change": 0}
for f in sorted((R / "small/path1").glob("*_2[1-5].jsonl")):
    ev = [json.loads(x) for x in f.read_text().split("\n") if x]
    if not ev[-1]["passed"]: o["unsolved"] += 1; o["unsolved, all read"] += set(W[f.stem.rsplit("_", 1)[0]]) <= {e["args"].get("path") for e in ev if e["kind"] == "tool" and e["name"] == "read_file" and not e["result"].startswith("Error")}
for f in sorted((R / "small/todo1").glob("*_2[1-5].jsonl")):
    t = [json.loads(x) for x in f.read_text().split("\n") if x]; t = [e for e in t if e["kind"] == "tool"]
    i = next((i for i, e in enumerate(t) if e["name"] == "update_plan" and set(e["args"]) == {"plan"}), None); j = next((i for i, e in enumerate(t) if e["name"] == "edit_file" and e["result"].startswith("Changed")), None); o["first plan after the first change"] += i is not None and j is not None and j < i
import planted
o["named file changed: another needed file too, solved of these, solved of the others"] = {}
for m in ("wrong", "plain"):
    a = [0, 0, 0]
    for t in planted.P:
        f = planted.P[t][2][0]
        if planted.P[t][1][0] == f: continue
        for r in range(21, 31):
            e = json.loads([x for x in (R / f"small/{m}/{t}_{r}.jsonl").read_text().split("\n") if x][-1])
            if f in e["changed"]: b = bool((set(W[t]) - {f}) & set(e["changed"])); a[0] += b; a[1 if b else 2] += e["passed"]
    o["named file changed: another needed file too, solved of these, solved of the others"][m] = a
(H / "read_out.json").write_text(json.dumps(o)); print(o)

"""Commands of the set-up `shell` that hold sed -i on a file of the project, changed no file and ended with exit code 0. usage: python3 -B silent_sed.py   Writes out_silent_sed.json"""
import json, pathlib, re
tests = {t["name"] for t in json.loads((pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world/out/tasks.json").read_text()) if t["set"] == "test"}
all_, quiet = 0, []
for f in sorted(pathlib.Path("records/shell").glob("*.jsonl")):
    if f.stem.rsplit("_", 1)[0] not in tests or int(f.stem.rsplit("_", 1)[1]) < 11: continue
    for e in map(json.loads, open(f)):
        if e["kind"] == "tool" and e["name"] == "run_command" and re.search(r"\bsed -i", e["args"].get("command", "")) and re.search(r"(kiosk|tests)/\w+\.py", e["args"]["command"]):
            all_ += 1
            if not e.get("changed") and "[exit code 0]" in e["result"]: quiet.append([f.stem, e["args"]["command"], e["result"][:200]])
json.dump({"sed -i on a project file": all_, "changed nothing, exit code 0": len(quiet), "list": quiet}, open("out_silent_sed.json", "w"), indent=1); print(all_, len(quiet))
for q in quiet: print(q[0], "|", q[1][:230].replace("\n", "\\n"), "|", q[2][:50])

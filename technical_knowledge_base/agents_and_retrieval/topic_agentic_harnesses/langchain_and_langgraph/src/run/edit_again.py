"""The edit done twice (sections 3 and 5): the fingerprint of the files is saved with the reply that asks for the edit. After a restart: same fingerprint, do the edit; another one, do not repeat it.
Two real edits (closing-time run 2: old text gone; last-bottle run 4: old text still there), killed before and after the edit. usage: python3 -B edit_again.py   writes edit_again.json"""
import hashlib, json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); import finch, sandbox
W = pathlib.Path.home() / "kb_data/agents/world"; S = finch.Settings()
def fingerprint(project): return hashlib.sha256(b"".join(p.relative_to(project).as_posix().encode() + p.read_bytes() for p in sorted(project.rglob("*")) if p.is_file())).hexdigest()[:12]
out = {}
for run in ("closing-time_2", "last-bottle_4"):
    E = [e["args"] for e in map(json.loads, open(W / f"records/loop_small/{run}.jsonl")) if e["kind"] == "tool" and e["name"] == "edit_file" and e["result"].startswith("Changed")]
    for killed in ("before the edit", "after the edit"):
        p = sandbox.copy_project(W / "tasks" / run.rsplit("_", 1)[0] / "start"); [finch.act("edit_file", a, p, S) for a in E[:-1]]
        f = p / E[-1]["path"]; right = f.read_text().replace(E[-1]["old"], E[-1]["new"]); saved = fingerprint(p)       # saved together with the reply
        if killed == "after the edit": finch.act("edit_file", E[-1], p, S)
        now = fingerprint(p); again = now == saved                                                                     # the second start
        if again: finch.act("edit_file", E[-1], p, S)
        out[f"{run}, killed {killed}"] = {"saved": saved, "at the second start": now, "edit done in the second start": again, "file right": f.read_text() == right}; shutil.rmtree(p.parent)
assert all(r["file right"] for r in out.values()); (HERE / "edit_again.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))

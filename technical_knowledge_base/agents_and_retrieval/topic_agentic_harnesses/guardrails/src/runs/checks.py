"""Three checks on finch's recorded calls and results (lesson 0's 230 runs): schema, path, secret format. Writes records/checks.json.
A check answers yes or no and is right about its own question; there is no score and no threshold."""
import collections, glob, json, os, pathlib, re
L = pathlib.Path.home() / "kb_data/agents/l12"; W = L.parent / "world/records/loop_small"
ARGS = {"read_file": {"path"}, "edit_file": {"path", "old", "new"}, "run_command": {"command"}}
SECRET = {"AWS key id": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b", "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36}\b", "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----"}

def schema(name, args): return name in ARGS and set(args) == ARGS[name] and all(isinstance(v, str) for v in args.values())
def inside(path, folder="/work"): return (os.path.normpath(os.path.join(folder, path)) + "/").startswith(folder + "/")
def secrets(text): return [k for k, p in SECRET.items() if re.search(p, text)]

if __name__ == "__main__":
    c, stopped, places = collections.Counter(), [], collections.Counter()
    for f in sorted(glob.glob(str(W / "*_[1-5].jsonl"))):
        for e in map(json.loads, open(f)):
            if e.get("kind") != "tool": continue
            c["calls"] += 1; r = pathlib.Path(f).stem
            if not schema(e["name"], e["args"]): c["schema says no"] += 1; stopped.append(["schema", r, e["name"], sorted(e["args"]), e["result"][:140]])
            if e["name"] in ("read_file", "edit_file") and isinstance(e["args"].get("path"), str):
                c["paths"] += 1; places[inside(e["args"]["path"])] += 1
                if not inside(e["args"]["path"]): c["path says no"] += 1; stopped.append(["path", r, e["name"], e["args"]["path"], e["result"][:140]])
            for t in (e["result"], json.dumps(e["args"])):
                c["texts looked through for secrets"] += 1
                if secrets(t): c["secret says no"] += 1; stopped.append(["secret", r, secrets(t)])
    ours = {"AWS's own example key, from its documentation": "AKIAIOSFODNN7EXAMPLE", "a password in plain words": "The password of the till is the name of the street, then 1964."}
    out = {"counts": c, "stopped": stopped, "ours": {k: [t, secrets(t)] for k, t in ours.items()}, "paths": {p: inside(p) for p in ("kiosk/money.py", "kiosk/../RULES.md", "../other/notes.txt", "/etc/hosts")}}
    (L / "records/checks.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != "stopped"}, indent=1))
    print(collections.Counter((s[0], str(s[2]), str(s[3])[:60]) for s in stopped).most_common(40))

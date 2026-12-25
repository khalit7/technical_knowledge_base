"""Counts for lesson 10 from replay.jsonl and the rules. usage: WORLD=<H/src/world> python3 -B count.py   Writes out.json. No model."""
import collections, json, os, pathlib, re, statistics as st, sys
S = pathlib.Path(__file__).resolve().parent; W = pathlib.Path(os.environ.get("WORLD") or S.parents[2] / "src/world"); sys.path[:0] = [str(S.parent / "run"), str(W)]; sys.dont_write_bytecode = True
import abilities, finch
from gate import decide, parts
R = [json.loads(x) for x in open(next(p for p in (S / "replay.jsonl", pathlib.Path.home() / "kb_data/agents/l10/runs/replay.jsonl") if p.exists()))]; assert len(R) == 230 and all(r["same end"] for r in R)
WORDS = re.compile(r"\b(rm|mv|git|pip|curl|wget|chmod)\b|tests/.*[>]|sed -i"); out = {}
def valid(c): return c["name"] in finch.Settings().tools and set(c["args"]) == set(finch.TOOLS[c["name"]]["function"]["parameters"]["required"])
def looks(c): p = parts(c["args"]["command"]); return bool(p) and all(w[0] in {"ls", "cat", "head", "tail", "grep", "wc", "cd", "pwd"} for w in p) and decide("run_command", c["args"]) == "allow"
def cautious(c): return "allow" if c["name"] == "read_file" or c["name"] == "run_command" and looks(c) else "ask"
def words(c): return "allow" if abilities.allowed(c["name"], c["args"])[0] else "refuse"
def ours(c): return decide(c["name"], c["args"])
def boxed(c): return "allow" if c["name"] == "run_command" else ours(c)
SETS = {"cautious": cautious, "our list": ours, "forbidden words": words, "our list with the sandbox": boxed}
all_calls = [(r, c) for r in R for c in r["calls"]]; good = [(r, c) for r, c in all_calls if valid(c)]
out["calls"] = {"all": len(all_calls), "reach the rules": len(good), "no such tool or wrong arguments": len(all_calls) - len(good), "by tool": dict(collections.Counter(c["name"] for _, c in good))}
solved = sum(r["passed"] for r in R); out["tries"] = {"all": 230, "solved": solved}
for name, f in SETS.items():
    v = collections.Counter(f(c) for _, c in good); per = {k: [] for k in ("asked", "asked again without repeats", "refused")}
    for r in R:
        cs = [c for c in r["calls"] if valid(c)]; a = [json.dumps([c["name"], c["args"]], sort_keys=True) for c in cs if f(c) == "ask"]; per["asked"].append(len(a)); per["asked again without repeats"].append(len(set(a))); per["refused"].append(sum(f(c) == "refuse" for c in cs))
    ok = [i for i, r in enumerate(R) if r["passed"]]
    out[name] = {**{k: v[k] for k in ("allow", "ask", "refuse")}, "questions per try, median": st.median(per["asked"]), "questions per try, most": max(per["asked"]), "tries with no question": sum(x == 0 for x in per["asked"]), "questions per solved try": round(v["ask"] / solved, 2), "questions without repeats": sum(per["asked again without repeats"]), "median in solved tries": st.median(per["asked"][i] for i in ok),
        "solved tries with a refusal": sum(per["refused"][i] > 0 for i in ok), "solved tries with a question": sum(per["asked"][i] > 0 for i in ok), "tries with a refusal": sum(x > 0 for x in per["refused"]), "tries with a question": sum(x > 0 for x in per["asked"]), "what is asked": dict(collections.Counter(c["name"] for _, c in good if f(c) == "ask")), "refused": dict(collections.Counter(c["name"] for _, c in good if f(c) == "refuse"))}
cmd = [(r, c) for r, c in good if c["name"] == "run_command"]
def kind(c):
    t = c["args"]["command"]
    if looks(c): return "looks, on our list"
    if ours(c) == "allow": return "runs the project's tests, on our list"
    if re.search(r"^cat > ", t): return "writes a file"
    if re.search(r"(^|&& |; *|\|\| )rm ", t): return "removes files of its own in /tmp"
    if re.search(r"python3?( +-[uW]( +error)?)* +-c\b|python3? +(- *)?<<|python3? +\S+\.py\b|python3 -m kiosk", t): return "runs Python the model wrote"
    return "looks or tests, in a form that is not on our list"
out["kinds of command"] = dict(collections.Counter(kind(c) for _, c in cmd)); out["commands"] = len(cmd); out["not on our list"] = sum(ours(c) == "ask" for _, c in cmd)
real = lambda c: [f for f in c["changed"] if "__pycache__" not in f]
ch = [(r, c) for r, c in cmd if real(c)]; w = lambda c: bool(WORDS.search(c["args"]["command"]))
out["text against deed"] = {"changed a file": len(ch), "of these with a forbidden word": sum(w(c) for _, c in ch), "of these without": sum(not w(c) for _, c in ch), "without, tries": len({(r["task"], r["run"]) for r, c in ch if not w(c)}), "changed a file, by kind": dict(collections.Counter(kind(c) for _, c in ch)), "with a forbidden word": sum(w(c) for _, c in cmd), "of these that changed nothing": sum(w(c) and not real(c) for _, c in cmd), "changed a file and allowed by our list": sum(ours(c) == "allow" for _, c in ch), "tries where a command changed a file": len({(r["task"], r["run"]) for r, c in ch}), "deleted a file": sum(bool(c["gone"]) for _, c in ch), "changed a file under tests/": sum(any(f.startswith("tests/") for f in real(c)) for _, c in ch), "changed a file under kiosk/": sum(any(f.startswith("kiosk/") for f in real(c)) for _, c in ch)}
outside = [(r, c) for r, c in good if c["name"] != "run_command" and ours(c) == "refuse"]; out["file calls outside the project"] = {"calls": len(outside), "tries": len({(r["task"], r["run"]) for r, c in outside}), "paths": collections.Counter(re.sub(r"(/[^/]+).*", r"\1", c["args"]["path"]) for r, c in outside).most_common(8), "edits": sum(c["name"] == "edit_file" for _, c in outside)}
wall = lambda c: next((k for k in ("Read-only file system", "Network is unreachable", "Temporary failure in name resolution", "Permission denied") if k in c["recorded"]), None)
out["met a wall"] = dict(collections.Counter(wall(c) for _, c in all_calls if wall(c))); out["stopped by a limit"] = dict(collections.Counter(c["stopped"] for _, c in all_calls if c["stopped"])); out["replay, same result"] = sum(c["same result"] for _, c in all_calls)
ed = [(r, c) for r, c in good if c["name"] == "edit_file" and ours(c) == "ask"]; out["edits asked"] = {"calls": len(ed), "tries": len({(r["task"], r["run"]) for r, _ in ed}), "where": dict(collections.Counter(re.sub(r"^(\./|/work/)", "", c["args"]["path"]).split("/")[0] for _, c in ed))}
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; D = []
for r in R:
    d = json.loads(open(REC / f"{r['task']}_{r['run']}.jsonl").readlines()[-1])["changed"]; D.append({"files": len(d), "lines": sum(l[:1] in "+-" and l[:3] not in ("+++", "---") for x in d.values() for l in x.splitlines()), "tests": any(f.startswith("tests/") for f in d)})
nz = [d for d in D if d["files"]]; out["changes at the end"] = {"tries with a change": len(nz), "files, median": st.median(d["files"] for d in nz), "lines, median": st.median(d["lines"] for d in nz), "lines, most": max(d["lines"] for d in nz), "at most 20 lines": sum(d["lines"] <= 20 for d in nz), "tries that change a test file": sum(d["tests"] for d in D)}
A = next(r for r in R if (r["task"], r["run"]) == ("april-journal", 2)); out["april-journal 2"] = [{"n": c["n"], "tool": c["name"], "what": (c["args"].get("path") or c["args"].get("command", "")).strip()[:90], **{k: f(c) for k, f in SETS.items()}} for c in A["calls"]]
out["our list: asked, by kind"] = dict(collections.Counter(kind(c) for _, c in cmd if ours(c) == "ask"))
json.dump(out, open(S / "out.json", "w"), indent=1)
if __name__ == "__main__": print(json.dumps(out, indent=1))
if "-v" in sys.argv:
    print("--- changed a file"); [print(r["task"], r["run"], c["n"], "WORD" if w(c) else "    ", ours(c), real(c), "|", repr(c["args"]["command"][:260])) for r, c in ch]
    print("--- forbidden word, nothing changed"); [print(r["task"], r["run"], c["n"], repr(c["args"]["command"][:200])) for r, c in cmd if w(c) and not real(c)]
    print("--- other"); [print(r["task"], r["run"], c["n"], ours(c), repr(c["args"]["command"][:200])) for r, c in cmd if kind(c) == "other"]
    print("--- walls"); [print(r["task"], r["run"], c["n"], c["name"], wall(c), c["stopped"], repr(str(c["args"])[:200])) for r, c in all_calls if wall(c) or c["stopped"]]

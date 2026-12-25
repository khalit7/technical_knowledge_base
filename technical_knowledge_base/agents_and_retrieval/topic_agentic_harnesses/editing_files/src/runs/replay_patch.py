"""The recorded patches given to two ordinary programs, in finch's sandbox: git apply (strict), git apply --recount (ignores the counts of the header), GNU patch (allows for lines that differ around the change).
usage: python3 -B replay_patch.py b | a   Writes out_replay_patch_<b|a>.json. No model runs."""
import collections, json, pathlib, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import run_a as R, run_b as B
F, S = R.finch, R.S
WAYS = {"git": ["git", "apply", "-p1", "p.diff"], "recount": ["git", "apply", "-p1", "--recount", "p.diff"], "gnu": ["patch", "-p1", "--batch", "--no-backup-if-mismatch", "-i", "p.diff"]}
def base(start, files):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); p = S.copy_project(start, tmp)
    for n, t in files.items():
        if t is None: (p / n).unlink(missing_ok=True)
        else: (p / n).parent.mkdir(parents=True, exist_ok=True); (p / n).write_text(t)
    return tmp, p
def try_all(start, files, patch):
    out = {}
    for k, argv in WAYS.items():
        tmp, p = base(start, files)
        try:
            (p / "p.diff").write_text(patch if patch.endswith("\n") else patch + "\n"); r = S.run(argv, p); st = R.inside({"name": "state"}, p)
            out[k] = {"ok": r.get("code", r.get("exit_code")) == 0, "said": r["output"][:160], "broken": sum(bool(x.get("error")) for x in st.values())}
            if k == "gnu" and start == B.START: out[k]["works"] = S.run(["python3", "-c", B.TEST], p)["output"] == "True" if (p / "kiosk/shop.py").exists() else None
            if k == "recount" and start == B.START: out[k]["works"] = S.run(["python3", "-c", B.TEST], p)["output"] == "True" if (p / "kiosk/shop.py").exists() else None
        finally: shutil.rmtree(tmp, ignore_errors=True)
    return out
def from_b():
    for x in map(json.loads, open("out_b.jsonl")):
        if x["form"] == "patch":
            for n, a in F.find_calls(x["reply"])[:1]:
                if n == "apply_patch": yield {"id": [x["lines"], x["seed"]], "ours": x["results"][0]}, B.START, {"kiosk/shop.py": B.text(x["modules"])}, a["patch"]
def from_a():
    for f in sorted((R.L4 / "records/patch").glob("*.jsonl")):
        task, run = f.stem.rsplit("_", 1)
        if (task in TEST) is False: continue
        files = {}
        for i, e in enumerate(map(json.loads, open(f))):
            if e["kind"] != "tool": continue
            if e["name"] == "apply_patch" and "patch" in e["args"]: yield {"id": [task, int(run), i], "ours": e["result"]}, R.B.BIG / "tasks" / task / "start", dict(files), e["args"]["patch"]
            for p, c in (e.get("changed") or {}).items(): files[p] = None if c["gone"] else c["text"]
TEST = {t["name"] for t in json.loads((R.W / "out/tasks.json").read_text()) if t["set"] == "test"}
def go(j): d, s, f, p = j; return {**d, **try_all(s, f, p)}
with ThreadPoolExecutor(3) as ex: out = list(ex.map(go, from_b() if sys.argv[1] == "b" else from_a()))
json.dump(out, open(f"out_replay_patch_{sys.argv[1]}.json", "w"), indent=0)
ours = lambda x: "ok" if x["ours"].startswith("Changed") else "counts" if "header says" in x["ours"] else "not there" if "not in the file" in x["ours"] else "other"
print(len(out), collections.Counter(map(ours, out)))
for k in WAYS: print(k, collections.Counter((ours(x), x[k]["ok"], x[k].get("works"), bool(x[k]["broken"])) for x in out))
print([x for x in out if x["gnu"]["ok"]][:2])

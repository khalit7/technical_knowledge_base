"""Judge the kept tries of the writing part again with the check of features.py as it is now. No model runs; the code that the model wrote runs only in the world's sandbox, as in run9.py. The records are not changed.
usage: python3 -B recheck.py      Writes check2.json (used by analyse9.py): set-up/feature_seed -> half1, half2, both, and what each check says, fact by fact."""
import importlib.util, json, os, pathlib, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import faults, features
import sandbox as S
W = faults.W; HERE = pathlib.Path(__file__).resolve().parent; R = pathlib.Path(os.environ.get("L9_RECORDS", pathlib.Path.home() / "kb_data/agents/l9/records")) / "write"
if len(sys.argv) > 1: s = importlib.util.spec_from_file_location("other", sys.argv[1]); features = importlib.util.module_from_spec(s); s.loader.exec_module(features)      # another version of the check: only compared, nothing written
F = {f["name"]: f for f in features.F}
def judge(p):
    r = json.loads(p.read_text()); f = F[r["item"]]
    with tempfile.TemporaryDirectory(prefix="l9_") as tmp:
        whole = S.copy_project(W / "project", pathlib.Path(tmp) / "together")
        for part, text in r["code"].items(): (whole / f[part]).write_text(text)
        done = S.run(["python3", "-c", features.check_code(f)], whole)
    m = re.search(r"^RESULT(.*)$", done["output"], re.M); res = json.loads(m[1]) if m else {"error": done["output"][-600:]}
    good = lambda k: isinstance(res.get(k), list) and all(res[k])
    return f"{r['setup'] if 'setup' in r else p.parent.name}/{p.stem}", dict(half1=good("half1"), half2=res.get("half2") is True, both="fits" if good("both") else "error" if not isinstance(res.get("both"), list) else "wrong text", check={k: res.get(k) for k in ("half1", "both", "error") if k in res}, was=[r["half1"], r["half2"], r["both"]], same_text=res.get("text") == r["check"].get("text"))
with ThreadPoolExecutor(4) as ex: out = dict(ex.map(judge, sorted(R.glob("*/*.json"))))
if len(sys.argv) == 1: (HERE / "check2.json").write_text(json.dumps(out, indent=0))
for k, v in out.items():
    now = [v["half1"], v["half2"], v["both"]]
    if now != v["was"]: print(k, "was", v["was"], "now", now)
    if not v["same_text"]: print(k, "THE TEXT IS NOT THE SAME AS IN THE FIRST CHECK")
print(len(out), "tries judged")

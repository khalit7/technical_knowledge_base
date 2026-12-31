"""Copy lesson 13's run results (small) into the page's src/data/, so the build never needs the large files.
usage: python3 collect.py   (reads ~/kb_data/data/l13/w/runs/*/result.json and ~/kb_data/data/l13/work/data.json)"""
import glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "data")
W = os.path.expanduser("~/kb_data/data/l13")
runs = {}
for f in sorted(glob.glob(os.path.join(W, "w", "runs", "*", "result.json"))):
    r = json.load(open(f)); n = os.path.basename(os.path.dirname(f))
    keep = {k: r[k] for k in r if k not in ("lrs",)}
    keep["evals"] = [{k: (round(v, 5) if isinstance(v, float) else v) for k, v in e.items()} for e in r["evals"]]
    keep["final"] = keep["evals"][-1]
    if "losses" in keep: keep["losses"] = keep["losses"][::2]
    home = os.path.expanduser("~")
    for k, v in list(keep.items()):                     # no absolute paths in the public repo: home becomes ~
        if isinstance(v, str) and v.startswith(home): keep[k] = "~" + v[len(home):]
    runs[n] = keep
json.dump({"data": json.load(open(os.path.join(W, "work", "data.json"))), "runs": runs}, open(os.path.join(OUT, "runs.json"), "w"), indent=0)
print(len(runs), "runs:", " ".join(runs))

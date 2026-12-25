"""Failed records for reading by hand. usage: python3 -B failed.py <label> [how many] [seed]    Draws failed records, at most one for each task, and prints for each: the end, what it changed, what the hidden test said."""
import json, pathlib, random, shutil, sys, tempfile, subprocess, re
import build_tasks as B, sandbox as S
label, n, seed = sys.argv[1], int((sys.argv + [20])[2]) if len(sys.argv) > 2 else 20, int(sys.argv[3]) if len(sys.argv) > 3 else 7
F = pathlib.Path.home() / "kb_data/agents/world/records" / label; rows = [json.loads(x) for x in open(F / "results.jsonl")]; bad = [r for r in rows if not r["passed"]]; r = random.Random(seed); names = sorted({x["task"] for x in bad}); r.shuffle(names)
for t in names[:n]:
    x = r.choice([b for b in bad if b["task"] == t]); ev = [json.loads(l) for l in open(F / f"{t}_{x['run']}.jsonl")]; tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_read_")); w = S.copy_project(B.OUT / t / "start", tmp)
    for f, d in ev[-1]["changed"].items():      # the change is put back with patch, inside the throwaway copy
        subprocess.run(["patch", "-s", "-p1", "--no-backup-if-mismatch"], cwd=w, input=d, text=True, capture_output=True)
    said = B.hidden(w, t); last = [l for l in said["output"].splitlines() if re.match(r"\w*(Error|Exception|Warning)|[-+] |KeyError", l)][:4]; shutil.rmtree(tmp)
    print(f"\n=== {t}_{x['run']} {x['why']}, {x['calls']} calls, hidden {x['hidden']} old {x['old']}\nREPLY {ev[-2]['reply'][:260]!r}\nTEST {last}\n" + "".join(l + "\n" for f, d in ev[-1]["changed"].items() for l in ([f] + [y for y in d.splitlines() if y[:1] in "+-" and y[:3] not in ("+++", "---")][:16])))

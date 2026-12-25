"""Counts of run A. usage: ~/kb_data/inference/venv_fast/bin/python -B analyse_a.py practice|test   Writes out_a_<set>.json. No model."""
import collections, json, pathlib, random, re, statistics as st, sys
from transformers import AutoTokenizer
L4 = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"
TOK = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True)
which = sys.argv[1]; rows = [json.loads(l) for l in open(L4 / f"results_{which}.jsonl")]; ARMS = [a for a in ("whole", "exact", "patch", "shell", "whole_check", "exact_check", "patch_check", "shell_check") if any(r["arm"] == a for r in rows)]
tasks = sorted({r["task"] for r in rows}); TOOL = {"whole": "write_file", "exact": "edit_file", "patch": "apply_patch", "shell": None}
AIM = re.compile(r"sed\s+(-\w+\s+)*-i|sed\s+-\w*i|(^|[^0-9&>])>{1,2}\s*(?!/dev/null|&)[\w./]+|\.write\(|write_text|\btee\b|\bpatch\b|\bmv\b|\bcp\b|git apply")
def interval(v, n=10000):
    r = random.Random(0); k = len(v); s = sorted(sum(r.choices(v, k=k)) / k for _ in range(n)); return [s[int(n * .025)], s[int(n * .975)]]
def why(name, res):
    for k, p in (("old text not there", r"found 0 times|old lines are not in"), ("found more than once", r"found \d+ times"), ("counts in the header wrong", r"its header says"), ("form of the patch", r"no lines '---|no part that|header cannot be read|begins with none"), ("no such file", r"FileNotFound"), ("wrong arguments", r"needs exactly")):
        if re.search(p, res): return k
    return "other"
out, per = {}, {}
for arm in ARMS:
    R = [r for r in rows if r["arm"] == arm]; t = TOOL[arm.split("_")[0]]; c = collections.Counter(); reasons = collections.Counter(); sizes, cmdsizes, wrong = [], [], collections.Counter(); broke_runs = set(); refused_runs = set(); breaks = []; notes = []
    for r in R:
        ev = [json.loads(l) for l in open(L4 / "records" / arm / f"{r['task']}_{r['run']}.jsonl")]; key = (r["task"], r["run"]); pieces = []
        for e in ev:
            if e["kind"] == "model": pieces = re.findall(r"<function=.*?(?:</function>|\Z)", e["text"], re.S)
            if e["kind"] != "tool": continue
            piece = pieces.pop(0) if pieces else ""; ch = e.get("changed") or {}; name = e["name"]
            if name == t:
                c["asked"] += 1
                if e["result"].startswith("Error"): c["refused"] += 1; reasons[why(name, e["result"])] += 1; refused_runs.add(key)
                else: sizes.append(len(TOK.encode(piece, add_special_tokens=False))); c["accepted"] += 1; c["accepted, nothing changed"] += not ch
                for x in e.get("notes") or []: notes.append(x)
            if name == "run_command":
                cmd = e["args"].get("command", ""); aim = bool(AIM.search(cmd))
                if ch: c["changed by a command"] += 1; cmdsizes.append(len(TOK.encode(piece, add_special_tokens=False)))
                elif aim: c["command meant to change, nothing changed"] += 1; c["of these, exit code 0"] += "[exit code 0]" in e["result"]
            for p, x in ch.items():
                if x["error"] and not x["error_before"]: c["breaks"] += 1; c["breaks by " + ("tool" if name == t else "command")] += 1; broke_runs.add(key); breaks.append([*key, name, p, x["error"]])
    per[arm] = {k: st.mean(r["passed"] for r in R if r["task"] == k) for k in tasks if any(r["task"] == k for r in R)}
    out[arm] = dict(runs=len(R), solved=sum(r["passed"] for r in R), range=interval(list(per[arm].values())), **c, reasons=dict(reasons), runs_with_refusal=len(refused_runs), runs_with_break=len(broke_runs), broken_at_end=sum(bool(r["broken_at_end"]) for r in R),
        tokens_per_change=st.median(sizes) if sizes else None, tokens_per_change_middle=[sorted(sizes)[int(len(sizes) * q)] for q in (.25, .75, .95)] if sizes else None, tokens_per_command_change=st.median(cmdsizes) if cmdsizes else None, median_out=st.median(r["tokens_out"] for r in R), median_in=st.median(r["tokens_in"] for r in R), median_calls=st.median(r["calls"] for r in R), median_seconds=st.median(r["seconds"] for r in R),
        ended=dict(collections.Counter(r["why"] for r in R)), solved_after_refusal=[sum(r["passed"] for r in R if (r["task"], r["run"]) in refused_runs), len(refused_runs)], solved_after_break=[sum(r["passed"] for r in R if (r["task"], r["run"]) in broke_runs), len(broke_runs)], tests_changed=sum(any(f.startswith("tests/") for f in r["changed"]) for r in R),
        patch_starts=dict(hunks=len(notes), wrong_start=sum(n["wrong_start"] != 0 for n in notes), several_places=sum(n["places"] > 1 for n in notes)) if notes else None, breaks_list=breaks)
def comp(a, b): d = [per[a][k] - per[b][k] for k in per[a] if k in per[b]]; return dict(a=a, b=b, points=st.mean(d) * 100, range=[100 * x for x in interval(d)])
pairs = [(a, "exact") for a in ("whole", "patch", "shell")] + [(f + "_check", f) for f in TOOL]; out["compared"] = [comp(a, b) for a, b in pairs if a in per and b in per]
json.dump(out, open(L4 / f"out_a_{which}.json", "w"), indent=1)
for a in ARMS: v = {k: x for k, x in out[a].items() if k != "breaks_list"}; print(a, json.dumps(v), "\n")
for x in out["compared"]: print(x["a"], "-", x["b"], round(x["points"], 1), [round(y, 1) for y in x["range"]])

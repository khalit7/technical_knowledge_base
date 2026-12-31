"""Lesson 14: copy the run outputs this page quotes from the lesson's work folder (~/kb_data/data/l14, outside the repo)
into src/data/l14_runs.json, so the page builds from the repo alone. Run after any new output; make_l14.py reads only
the copy. Fails loudly on a malformed file; a missing output is simply absent (the page then shows PENDING).
Inputs: work/pool.json (make_pool.py), work/gen_log.jsonl (rephrase.py), work/mix_med.json and work/mix_two.json
(build_mixes.py), work/diversity.json (diversity.py), w/runs/<run>/result.json (train_l14.py), the world's FineWeb runs,
lesson 11's l11_e8_s0 and its fw_heldout evaluation of fineweb_s0; the example page (doc id chosen by hand from
diversity.json's candidates, EXAMPLE below) with its two rewrites (a one-segment page, so the whole page).
usage (from src/): <a python with pandas> lesson/collect_l14.py
"""
import glob, json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.expanduser("~/kb_data/data/l14"); WR = os.path.expanduser("~/kb_data/data/world/runs")
L11 = os.path.expanduser("~/kb_data/data/l11")
EXAMPLE = 447320      # doc id of the page shown in section 1 (chosen 2026-12-31 from diversity.json candidates: a one-segment page, no personal data)
KEEP = ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu", "bpb_fw_heldout", "hellaswag_acc", "arc_easy_acc", "piqa_acc",
        "sciq_acc", "hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc", "step", "tokens"]
out = {}
def j(p): return json.load(open(p)) if os.path.exists(p) else None
out["pool"] = j(f"{L}/work/pool.json")
if os.path.exists(f"{L}/work/gen_log.jsonl"):
    out["gen_log"] = [json.loads(l) for l in open(f"{L}/work/gen_log.jsonl") if not json.loads(l).get("smoke")]
for w in ("med", "two"):
    if j(f"{L}/work/mix_{w}.json"): out[f"mix_{w}"] = j(f"{L}/work/mix_{w}.json")
out["leftover"] = j(f"{L}/work/leftover.json")
out["qa_extra"] = j(f"{L}/work/qa_extra.json")
out["num_kept"] = j(f"{L}/work/num_kept.json")
d = j(f"{L}/work/diversity.json")
if d: out["diversity"] = {k: v for k, v in d.items() if k != "example_candidates"}
def final(p):
    r = j(p)
    if not r: return None
    f = r["final"]; assert f["tokens"] == 159973376, p
    return dict({k: f[k] for k in KEEP if k in f}, epochs=r.get("epochs"), recipe_tokens=r.get("recipe_tokens"), seed=r["seed"])
out["runs"] = {}
for p in sorted(glob.glob(f"{L}/w/runs/*/result.json")):
    out["runs"][p.split("/")[-2]] = final(p)
out["world_fineweb"] = {f"fineweb_s{s}": final(f"{WR}/fineweb_s{s}/result.json") for s in range(3)}
e8 = final(f"{L11}/w/runs/l11_e8_s0/result.json")
if e8: out["l11_e8_s0"] = e8
hx = j(f"{L11}/work/fineweb_s0_heldout.json")
if hx: out["l11_fineweb_s0_heldout"] = hx
if EXAMPLE is not None:
    import pandas as pd
    seg = pd.read_parquet(f"{L}/gen/segments.parquet"); s = seg[(seg.doc == EXAMPLE) & (seg.seg == 0)].iloc[0]
    ex = {"doc": EXAMPLE, "source": s.text}
    for st in ("medium", "qa"):
        p = f"{L}/gen/{st}_docs.parquet"
        if os.path.exists(p):
            t = pd.read_parquet(p).set_index("doc").text; ex[st] = t[EXAMPLE] if EXAMPLE in t.index else None   # one-segment page: the whole rewrite
    out["example"] = ex
json.dump(out, open(f"{H}/data/l14_runs.json", "w"), indent=0, ensure_ascii=False)
print("runs:", sorted(out["runs"]), "| keys:", sorted(out))

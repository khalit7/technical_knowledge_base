"""Collect the bake-off's runs into src/data/runs.json (small; the page's build reads only this file).
Reads the world's runs (~/kb_data/data/world/runs/<name>/result.json, reused unchanged) and this lesson's runs
(~/kb_data/data/l20/w/runs/<name>/result.json: the three new arms, the reruns that add the raw web reference, and
<name>_eval for saved world models evaluated once more). A rerun of a world run must reproduce the world's final
numbers exactly (sparrow is deterministic); the check is written beside it.
usage: python3 src/lesson/collect.py"""
import json, os, glob

WR = os.path.expanduser("~/kb_data/data/world/runs")
LR = os.path.expanduser("~/kb_data/data/l20/w/runs")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "runs.json")
KEYS = ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu", "bpb_raw_web", "hellaswag_acc", "arc_easy_acc", "piqa_acc",
        "sciq_acc", "hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]
ARMS = {  # arm: (where its training runs are, run name pattern)
    "raw": ("world", "raw_s{}"), "first": ("world", "first_s{}"), "first_noqual": ("world", "first_noqual_s{}"),
    "fineweb": ("world", "fineweb_s{}"), "fwedu": ("l20", "l20_fwedu_s{}"), "dclm": ("l20", "l20_dclm_s{}"),
    "fphrase": ("l20", "l20_fphrase_s{}"),
}


def load(path):
    return json.load(open(path)) if os.path.exists(path) else None


out = {"_about": "written by src/lesson/collect.py from run result files; do not edit by hand", "arms": {}, "reruns": []}
for arm, (where, pat) in ARMS.items():
    seeds = []
    for s in range(3):
        name = pat.format(s)
        r = load(os.path.join(WR if where == "world" else LR, name, "result.json"))
        if r is None: continue
        fin = {k: r["final"][k] for k in KEYS if k in r["final"]}
        src = ("world runs/" if where == "world" else "l20 runs/") + name
        if "bpb_raw_web" not in fin:          # the raw web reference: a rerun of the same run, or the saved model evaluated
            rr = load(os.path.join(LR, name, "result.json")) if where == "world" else None
            ev = load(os.path.join(LR, name + "_eval", "result.json"))
            if rr is not None:
                same = all(abs(rr["final"][k] - r["final"][k]) < 1e-12 for k in fin)
                out["reruns"].append(dict(run=name, identical=same, world=r["final"].get("bpb_c4_domains"), rerun=rr["final"].get("bpb_c4_domains")))
                fin["bpb_raw_web"] = rr["final"]["bpb_raw_web"]; src += " (+ raw web from l20 rerun)"
            elif ev is not None:
                same = all(abs(ev["eval"][k] - r["final"][k]) < 1e-3 for k in fin if k.startswith("bpb"))
                out["reruns"].append(dict(run=name + "_eval", identical=same, world=r["final"].get("bpb_c4_domains"), rerun=ev["eval"].get("bpb_c4_domains")))
                fin["bpb_raw_web"] = ev["eval"]["bpb_raw_web"]; src += " (+ raw web from its saved model)"
        seeds.append(dict(seed=s, name=name, source=src, epochs=r["epochs"], recipe_tokens=r["recipe_tokens"],
                          tokens=r["tokens"], final=fin))
    out["arms"][arm] = seeds
for k in ["fwedu", "dclm", "fphrase"]:
    m = load(os.path.expanduser(f"~/kb_data/data/l20/work/{k}_meta.json"))
    if m: out.setdefault("samples", {})[k] = {x: m[x] for x in ["repo", "revision", "tokens", "docs", "read_on", "parts"]}
m = load(os.path.expanduser("~/kb_data/data/l20/work/raw_web_meta.json"))
if m: out["raw_web"] = m
json.dump(out, open(OUT, "w"), indent=1)
print({a: len(v) for a, v in out["arms"].items()}, "reruns", out["reruns"])

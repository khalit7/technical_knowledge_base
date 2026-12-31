"""Copies the lesson's measured outputs into src/data/out/ (run after the scripts in this folder have run in the lesson's
work folder, ~/kb_data/data/l10, and the sparrow runs have finished). Only counts, masked examples and harmless sentences are
copied: the per-page tables and the private contexts stay out of the repository. Also writes out/gap.json from the runs'
result.json files (the world's first_wet_s0/s1 and fineweb_s0..s2, this lesson's l10_comp_s0/s1).
usage: python3 collect.py"""
import os, json, shutil, hashlib
W = os.path.expanduser("~/kb_data/data/l10"); WORLD = os.path.expanduser("~/kb_data/data/world")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
for f in ["pii_summary.json", "pii_kinds.json", "examples_masked.json", "tox_summary.json", "tox_examples.json", "takedown.json",
          "rights.json", "four.json", "robots_summary.json", "robots_example.json", "recipe_comp.json", "recipe_comp_corrected.json", "robots_top_hosts.json", "pii_split.json", "robots_ccbot.json", "pii_dolma_ip.json"]:
    src = os.path.join(W, "work", f)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT, f))
    else: print("missing", f)
if os.path.exists(os.path.join(W, "models", "sha256.txt")): shutil.copy(os.path.join(W, "models", "sha256.txt"), os.path.join(OUT, "models.txt"))
if os.path.exists(os.path.join(W, "robots", "idx", "manifest.json")): shutil.copy(os.path.join(W, "robots", "idx", "manifest.json"), os.path.join(OUT, "robots_index_manifest.json"))
KEYS = ["bpb_c4_domains", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc", "bpb_wikipedia", "bpb_fineweb_edu",
        "hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]
gap = {}
for name, root in [("first_wet_s0", WORLD), ("first_wet_s1", WORLD), ("fineweb_s0", WORLD), ("fineweb_s1", WORLD), ("fineweb_s2", WORLD),
                   ("l10_comp_s0", os.path.join(W, "w")), ("l10_comp_s1", os.path.join(W, "w"))]:
    p = os.path.join(root, "runs", name, "result.json")
    if not os.path.exists(p): print("missing run", name); continue
    d = json.load(open(p)); raw = open(p, "rb").read()
    gap[name] = dict(recipe=d["recipe"], seed=d["seed"], data_seed=d["data_seed"], tokens=d["tokens"], steps=d["steps"], weights=d["weights"],
                     recipe_tokens=d["recipe_tokens"], epochs=d["epochs"], final={k: d["final"][k] for k in KEYS},
                     result_sha256=hashlib.sha256(raw).hexdigest())
json.dump(gap, open(os.path.join(OUT, "gap.json"), "w"), indent=1)
print("runs", sorted(gap))

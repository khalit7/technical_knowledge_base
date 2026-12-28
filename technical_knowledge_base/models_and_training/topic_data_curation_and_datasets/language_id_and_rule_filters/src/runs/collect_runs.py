"""Copy what the page needs from this lesson's sparrow runs ($L4/runs/l4_*/result.json) into src/data/runs.json, and $L4/recipes.json into src/data/recipes.json. runs.json:
recipe, seed, epochs, recipe tokens, every final measure, and C4 bits per byte at each evaluation. Standard library only.
usage: L4=~/kb_data/data/l4/w python3 collect_runs.py"""
import glob, json, os
L4 = os.path.expanduser(os.environ.get("L4", "~/kb_data/data/l4/w"))
HERE = os.path.dirname(os.path.abspath(__file__))
out = {}
for f in sorted(glob.glob(os.path.join(L4, "runs", "l4_*", "result.json"))):
    r = json.load(open(f))
    out[r["name"]] = dict(recipe=r["recipe"], seed=r["seed"], tokens=r["tokens"], steps=r["steps"], epochs=r["epochs"],
                          recipe_tokens=r["recipe_tokens"], train_seconds=r["train_seconds"],
                          final={k: v for k, v in r["final"].items() if isinstance(v, (int, float))},
                          c4_curve=[[e["tokens"], e["bpb_c4_domains"]] for e in r["evals"]])
json.dump(out, open(os.path.join(HERE, "..", "data", "runs.json"), "w"), indent=1)
json.dump(json.load(open(os.path.join(L4, "recipes.json"))), open(os.path.join(HERE, "..", "data", "recipes.json"), "w"), indent=1)   # pages and tokens of each recipe (build_recipes.py)
print(len(out), "runs:", ", ".join(out))

"""How many distinct problems (pairs a, b) each set's runs read in their 195 x 64 = 12,480 rows, with the row order
l16_sft.py uses (numpy default_rng(seed).permutation). Fix list v2, E5. Output: lesson/out/l16_seen.json.
usage: l16_seen.py  (the world venv's python, for numpy)"""
import json, os
import numpy as np
L16 = os.path.expanduser("~/kb_data/data/l16"); HERE = os.path.dirname(os.path.abspath(__file__))
steps = json.load(open(os.path.join(HERE, "out", "l16_steps.json")))["steps"]; batch = 64; out = {}
for arm in ["correct", "wrong20", "shuffled20", "neardup30"]:
    rows = [json.loads(x) for x in open(os.path.join(L16, "sft", arm + ".jsonl"))]
    out[arm] = dict(rows=len(rows), distinct_in_set=len({(r["a"], r["b"]) for r in rows}), seen={})
    for seed in (0, 1, 2):
        order = []; g = np.random.default_rng(seed)
        while len(order) < steps * batch: order += g.permutation(len(rows)).tolist()
        read = order[:steps * batch]
        out[arm]["seen"][seed] = dict(rows_read=len(read), distinct=len({(rows[i]["a"], rows[i]["b"]) for i in read}))
json.dump(out, open(os.path.join(HERE, "out", "l16_seen.json"), "w"), indent=1)
print(json.dumps(out, indent=1))

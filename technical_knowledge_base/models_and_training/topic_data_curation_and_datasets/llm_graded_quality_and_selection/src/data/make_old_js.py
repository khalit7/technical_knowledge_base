"""Writes parts/24_js_lg_old_data.js (window.LGO) from old/old_data.json: the data of the older pages' figures this lesson
keeps (DSIR lengths, the rebuilt Nemotron-CC matrix, the repetition calculator's constant, the Qwen3 perplexity histogram,
Nemotron-CC levels scored by two classifiers, CCNet perplexities of 2,617 documents). Run by build.sh."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "..", "old", "old_data.json")))
d["cc_ppl"] = [None if p is None else round(p, 1) for p in d["cc_ppl"]]
s = "// written by src/data/make_old_js.py from src/old/old_data.json; do not edit by hand\nwindow.LGO=" + json.dumps(d, separators=(",", ":")) + ";\n"
open(os.path.join(H, "..", "parts", "24_js_lg_old_data.js"), "w").write(s)

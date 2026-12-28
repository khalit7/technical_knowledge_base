"""Writes parts/23_js_jd_worked.js (window.JDW) from data/worked_full.json and data/examples.json. Stdlib only;
run by build.sh. The two inputs are written by worked_example.py --full and examples.py (world venv)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
w = json.load(open(os.path.join(H, "worked_full.json")))
ex = json.load(open(os.path.join(H, "examples.json")))
out = dict(sentence=w["sentence"], arc=w["arc"], c4=w["c4_full"], page=ex)
js = "// written by src/data/make_page_js.py from data/worked_full.json and data/examples.json; do not edit by hand\nwindow.JDW=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n"
open(os.path.join(H, "..", "parts", "23_js_jd_worked.js"), "w").write(js)

# the old pages' published comparisons (old/make_ablations.py), for Advanced A6 and A7
ab = json.load(open(os.path.join(H, "..", "old", "ablations.json")))
js = "// written by src/data/make_page_js.py from old/ablations.json (old/make_ablations.py); do not edit by hand\nwindow.JDO=" + json.dumps({"ablations": ab}, ensure_ascii=False, separators=(",", ":")) + ";\n"
open(os.path.join(H, "..", "parts", "24_js_jd_old.js"), "w").write(js)

"""Writes ../parts/22_js_nm_data.js (window.NMD) from out/*.json. Stdlib only; run by build.sh.
out/examples.json  a6_examples.py (masked example pages)      out/lsh.json     a3_lsh.py
out/scurve.json    a4_scurve.py                                out/bug.json     a5_bug.py
out/sparrow.json   a7_sparrow.py (written when the runs end; optional until then)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
o = lambda n: json.load(open(os.path.join(H, "out", n)))
D = {"ex": o("examples.json"), "lsh": o("lsh.json"), "sc": o("scurve.json"), "bug": o("bug.json"), "bx": o("bug_example.json")}
D["lsh"].pop("chain_examples", None)
if os.path.exists(os.path.join(H, "out", "sparrow.json")): D["sp"] = o("sparrow.json")
s = json.dumps(D, ensure_ascii=False, separators=(",", ":"))
open(os.path.join(H, "..", "parts", "22_js_nm_data.js"), "w").write(
    "// written by src/data/make_page_js.py from src/data/out/*.json; do not edit by hand\nwindow.NMD=" + s + ";\n")

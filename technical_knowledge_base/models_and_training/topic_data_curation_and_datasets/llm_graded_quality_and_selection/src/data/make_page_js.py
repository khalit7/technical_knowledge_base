"""Writes parts/22_js_lg_data.js (window.LG) from data/lg_data.json ("fig") and data/fineweb_edu_prompt.txt (FineWeb-Edu's
prompt, verbatim from HuggingFaceFW/fineweb-edu-classifier revision 284663cb, utils/prompt.txt). Run by build.sh."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "lg_data.json")))["fig"]
d["prompt"] = open(os.path.join(H, "fineweb_edu_prompt.txt"), encoding="utf-8").read()
s = "// written by data/make_page_js.py from data/lg_data.json; do not edit\nwindow.LG=" + json.dumps(d, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/") + ";\n"
open(os.path.join(H, "..", "parts", "22_js_lg_data.js"), "w", encoding="utf-8").write(s)
print("22_js_lg_data.js", len(s), "bytes")

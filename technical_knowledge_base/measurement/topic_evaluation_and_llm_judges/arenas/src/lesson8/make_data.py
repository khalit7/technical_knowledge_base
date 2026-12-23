"""make_data.py: writes ../parts/22_js_l8_data.js (window.ARL) from out/lesson8.json (analyse.py). Do not edit the
output by hand. Run: python3 make_data.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
r = json.load(open(os.path.join(HERE, "out/lesson8.json")))
keep = ["claude_matrix", "claude_bt", "by_hand", "claude_fit_check", "elo", "elo_traces", "claude_intervals", "claude_style",
        "rule", "rule_intervals_requests", "rule_intervals_votes", "rule_gaps", "rule_ties", "rule_style", "best_of_n", "closing"]
d = {k: r[k] for k in keep}
d["mtbench"] = {lab: {"intervals": r["mtbench"][lab]["intervals"], "raw_win_rate": r["mtbench"][lab]["raw_win_rate"]} for lab in ("people", "gpt4")}
s = "// written by src/lesson8/make_data.py from src/lesson8/out/lesson8.json; do not edit by hand\nwindow.ARL=" + json.dumps(d, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "../parts/22_js_l8_data.js"), "w").write(s)
print(len(s), "bytes")

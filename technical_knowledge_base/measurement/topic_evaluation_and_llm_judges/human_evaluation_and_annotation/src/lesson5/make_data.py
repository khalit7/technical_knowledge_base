"""make_data.py: writes ../parts/22_js_l5_data.js (window.L5) from out/lesson5.json and out/robin_pair.json.
Run after analyse.py and robin_pair.py: python3 make_data.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "out", "lesson5.json")))
d["robin_pair"] = json.load(open(os.path.join(HERE, "out", "robin_pair.json")))
d["round1"] = json.load(open(os.path.join(HERE, "out", "round1.json")))
d["round2"] = json.load(open(os.path.join(HERE, "out", "round2.json")))
d["round4"] = json.load(open(os.path.join(HERE, "out", "round4.json")))
d["round5"] = json.load(open(os.path.join(HERE, "out", "round5.json")))
open(os.path.join(HERE, "..", "parts", "22_js_l5_data.js"), "w").write(
    "// lesson 5 data: src/lesson5/out/lesson5.json (analyse.py) and robin_pair.json (robin_pair.py), written by make_data.py\n"
    "window.L5=" + json.dumps(d, separators=(",", ":"), ensure_ascii=False) + ";\n")

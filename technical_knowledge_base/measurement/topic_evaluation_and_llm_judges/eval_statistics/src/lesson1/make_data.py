"""make_data.py: writes ../parts/22_js_l1_data.js (window.ESL, the Reading tab's figure data) from out/lesson1.json.
Run after analyse.py (repo Python is enough: no torch). Every number a figure draws is also in its caption."""
import json, os
from decimal import Decimal, ROUND_HALF_UP


def h3(x):   # three decimals, half up (0.3025 -> 0.303), as the prose prints it
    return str(Decimal(str(x)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "out/lesson1.json")))
ck = d["checkpoints"]
o = {
    "draws": {"dpo": ck["robin-dpo"]["draws"], "dpo800": ck["robin-dpo"]["score"]},
    "one": d["one_draw"],
    "hist": {"obs": ck["robin-dpo"]["hist"], "eq": ck["robin-dpo"]["hist_equal"]},
    "k": {str(k): v for k, v in ck["robin-dpo"]["se_by_K"].items()},
    "clu": [{"name": n, "naive": ck[n]["se_naive_800"], "clu": ck[n]["se_clustered"]} for n in ("robin-sft", "robin-dpo", "robin-grpo")],
    "grid": d["paired"]["grid"],
    "boot": {k: d["bootstrap"][k] for k in ("hist", "hist_lo", "hist_w", "B", "sd_mean", "formula_se", "pct_lo", "pct_hi")},
    "dpo_score": ck["robin-dpo"]["score"],
    "seeds": {s: {"names": v["names"], "scores": v["scores"], "se": v["se_eval"], "lab": [h3(x) for x in v["scores"]]} for s, v in d["seeds"].items()},
    "mde": {"paired_sd": d["power"]["dpo_twins"]["sd_diff"], "unpaired_sd": d["power"]["unpaired_one_answer"]["sd_diff"], "z": d["power"]["z_sum"]},
}
if "fresh" in d:
    o["fresh"] = {k: d["fresh"][k] for k in ("sets", "dpo", "grpo", "n", "formula_se_dpo_200")}
if "greedy" in d:
    o["greedy"] = d["greedy"]["robin-dpo"]
s = "// written by src/lesson1/make_data.py from src/lesson1/out/lesson1.json; do not edit by hand\nwindow.ESL=" + json.dumps(o, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "../parts/22_js_l1_data.js"), "w").write(s)
print(len(s), "bytes")

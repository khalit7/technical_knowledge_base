"""make_data.py: writes parts/22_js_ts_0data.js (window.TSD) from out/trace.json and out/runs.json (trace_step.py).
Run by build.sh; plain Python 3, no third-party libraries."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
tr = json.load(open(os.path.join(HERE, "out/trace.json")))
rn = json.load(open(os.path.join(HERE, "out/runs.json")))


def thin(rows, col):
    """every step for the first 100, then every 5th: enough for a curve at the printed precision"""
    return [[r[0], r[col]] for r in rows if r[0] <= 100 or r[0] % 5 == 0]


ex = tr["example"]
toks = tr["window0_tokens"]
d = {
    "_": "written by src/make_data.py from src/out/trace.json and src/out/runs.json; do not edit by hand",
    "B": tr["B"], "T": tr["T"],
    "window0": toks[:257],
    "example_pos": ex["pos"],
    "eot": tr["eot_positions"],
    "top_init": ex["top5_init"], "top_robin": ex["top5_robin_base"],
    "p_init": ex["p_target_init"], "p_robin": ex["p_target_robin_base"], "target": ex["target"],
    "grad_groups": tr["grad_norm_by_group"], "grad_blocks": tr["grad_norm_by_block"], "grad_norm": tr["grad_norm_before_clip"],
    "dog": [[r["step"], r["g"], r["m_hat"], r["sqrt_v_hat"], r["move"], r["lr"]] for r in tr["dog_trace"]],
    "runs": {k: {"loss": thin(v["rows"], 1), "gn": thin(v["rows"], 2), "lr": thin(v["rows"], 3),
                 "heldout": v["heldout_plain"]} for k, v in rn.items() if k in ("warm300_lr3e-3", "warm0_lr3e-3")},
    "gn_all": [[r[0], r[2]] for r in rn["warm300_lr3e-3"]["rows"]],
}
out = os.path.join(HERE, "parts/22_js_ts_0data.js")
with open(out, "w") as f:
    f.write("// " + d["_"] + "\nwindow.TSD=" + json.dumps(d, separators=(",", ":"), ensure_ascii=False) + ";\n")
print("wrote", out, os.path.getsize(out), "bytes")

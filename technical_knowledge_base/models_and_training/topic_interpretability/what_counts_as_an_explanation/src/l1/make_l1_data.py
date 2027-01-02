"""make_l1_data.py: every number the lesson prints, from the recorded runs.
Reads l1/out/wired_checks.json (wired_checks.py) and, when present, l1/out/magpie_checks.json (magpie_checks.py).
Writes l1/out/prose.json (the @@key@@ values build.sh puts in the text) and parts/22_js_it1_data.js (the figures' data).
Decimals are rounded half-up with decimal.Decimal so a rebuild in another Python gives the same page."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
def f(x, n=2):
    r = str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))
    return r[1:] if r.startswith("-") and not r.strip("-0.") else r          # no "-0.00"
def rng(xs, n=2):
    a, b = f(min(xs), n), f(max(xs), n)
    return a if a == b else f"{a} to {b}"
P, D = {}, {}

w = json.load(open(os.path.join(O, "wired_checks.json")))
b, pr, ab, at, sa = w["behaviour"], w["probes"], w["ablation"], w["attention_vs_ablation"], w["saliency"]
P.update(
    w_acc=f(b["repeated_half"]["acc"]), w_ld=f(b["repeated_half"]["logit_diff"]),
    w_half4=f(b["half_4"]["acc"]), w_half8=f(b["half_8"]["acc"]), w_rule=f(b["shuffled_second_copy_follows_rule"]),
    w_rand_acc=rng(b["randomised_acc"]),
    w_prev_w=f(pr["previous_block_previous"]["test"]), w_prev_r=rng(pr["previous_block_previous"]["randomised_model_test"]),
    w_cur_w=f(pr["decoy_current"]["test"]), w_cur_r=rng(pr["decoy_current"]["randomised_model_test"]),
    w_zero_prev_acc=f(pr["previous_block_zeroed"]["acc"]), w_zero_decoy_acc=f(pr["decoy_block_zeroed"]["acc"]),
    w_zero_decoy_ld=f(pr["decoy_block_zeroed"]["logit_diff"]),
    w_abl_10_acc=f(ab["zero:1.0"]["acc"]), w_abl_10_ld=f(ab["zero:1.0"]["logit_diff"]),
    w_abl_11_acc=f(ab["zero:1.1"]["acc"]), w_abl_11_ld=f(ab["zero:1.1"]["logit_diff"]),
    w_abl_both_acc=f(ab["zero:1.0+1.1"]["acc"]), w_abl_both_ld=f(ab["zero:1.0+1.1"]["logit_diff"]),
    w_abl_00_acc=f(ab["zero:0.0"]["acc"]), w_abl_01_acc=f(ab["zero:0.1"]["acc"]), w_abl_01_ld=f(ab["zero:0.1"]["logit_diff"]),
    w_att_00=f(at["0.0"]["max_weight"], 3), w_att_01=f(at["0.1"]["max_weight"], 3), w_att_10=f(at["1.0"]["weight_on_answer_position"]),
    w_att_11=f(at["1.1"]["weight_on_answer_position"]),
    w_drop_10=f(at["1.0"]["zero_ablation_logit_diff_drop"]), w_drop_11=f(at["1.1"]["zero_ablation_logit_diff_drop"]),
    w_drop_00=f(at["0.0"]["zero_ablation_logit_diff_drop"]), w_drop_01=f(at["0.1"]["zero_ablation_logit_diff_drop"]),
    w_sal_w=f(sa["wired_share_on_those"]), w_sal_r=rng(sa["randomised_share_on_those"]), w_sal_u=f(sa["uniform_share"]),
    w_sal_q=str(sa["query_position"]), w_sal_npos=str(sa["query_position"] + 1),
    w_shuf_acc=f(b["shuffled_second_copy_acc"]), w_zero_tok_acc=f(pr["token_block_zeroed"]["acc"]),
    w_prev_r_early=rng(pr["previous_block_previous"]["randomised_early_positions_2_to_6"]),
    w_prev_r_late=rng(pr["previous_block_previous"]["randomised_late_positions_19_to_24"]),
    w_sal_r_allq=rng(sum([v["randomised"] for v in sa["by_query_position"].values()], [])),
    w_sal_w_allq=rng([v["wired"] for v in sa["by_query_position"].values()]),
)
D["wired"] = dict(att={k: [v["max_weight"], v["zero_ablation_logit_diff_drop"]] for k, v in at.items()},
                  sal_w=sa["wired_mean_map"], sal_r=sa["randomised_mean_map_seed0"], sal_q=sa["query_position"],
                  sal_pos=sa["positions_the_mechanism_uses"], ablation=ab)

mp = os.path.join(O, "magpie_checks.json")
if os.path.exists(mp):
    import make_l1_magpie
    make_l1_magpie.add(json.load(open(mp)), P, D, f, rng)

op = json.load(open(os.path.join(O, "open_prompt.json")))
P["op_p"] = rng([op[f"seed{k}_trained"]["p_lily"] for k in range(3)], 3); P["op_ld"] = rng([op[f"seed{k}_trained"]["ld"] for k in range(3)], 1)
P["op_pu"] = rng([op[f"seed{k}_untrained"]["p_lily"] for k in range(3)], 4)
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, sort_keys=True)
with open(os.path.join(H, "..", "parts", "22_js_it1_data.js"), "w") as fh:
    fh.write("// written by src/l1/make_l1_data.py from l1/out/*.json; do not edit by hand\nwindow.IT1D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print("prose keys", len(P))

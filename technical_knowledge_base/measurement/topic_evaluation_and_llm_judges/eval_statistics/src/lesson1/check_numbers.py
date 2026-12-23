"""Every number the Reading tab quotes from robin's runs, recomputed from out/lesson1.json and looked up in the built page.
usage: python3 check_numbers.py   (after analyse.py and build.sh); exit status 1 when a number is missing."""
import json, re, sys, html
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
here = Path(__file__).resolve().parent
d = json.loads((here / "out/lesson1.json").read_text())
page = (here.parent.parent / "index.html").read_text()
read = page[page.index('id="t-read"'):page.index('id="t-adv"')]
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", read, flags=re.S))))


def r(x, k):   # half-up rounding, as the prose prints
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))


def pts(x, k=1):
    return r(x * 100, k)


C = d["checkpoints"]; dpo, grpo, sft = C["robin-dpo"], C["robin-grpo"], C["robin-sft"]
P, B, W, F, G, S, M = d["paired"], d["bootstrap"], d["power"], d["fresh"], d["greedy"], d["seeds"], d["one_draw"]
want = {
    "dpo score": r(dpo["score"], 3), "grpo score": r(grpo["score"], 3), "four draws": ", ".join(r(x, 3) for x in dpo["draws"][:3]),
    "one draw passes": f"{M['passes']} of 200", "one draw se": r(M["se"], 4), "one draw lo": r(M["lo"], 3), "one draw hi": r(M["hi"], 3),
    "p(1-p)": r(M["p1p"], 4), "dpo p1p": r(dpo["p1p"], 4), "dpo within": r(dpo["within"], 4), "dpo between": r(dpo["between"], 4),
    "hist 103": "103 requests passed 4 of 4", "equal 89": r(dpo["hist_equal"][4], 1),
    "se K1": pts(dpo["se_by_K"]["1"], 2), "se K4": pts(dpo["se_by_K"]["4"], 2), "se K16": pts(dpo["se_by_K"]["16"], 2), "se Kinf": pts(dpo["se_by_K"]["1000"], 2),
    "greedy": r(G["robin-dpo"]["score"], 3), "greedy se": pts(G["robin-dpo"]["se"], 2),
    "naive dpo": pts(dpo["se_naive_800"], 2), "clu dpo": pts(dpo["se_clustered"], 2), "clu grpo": pts(grpo["se_clustered"], 2), "clu sft": pts(sft["se_clustered"], 2),
    "paired se": pts(P["se_paired"], 2), "unpaired se": pts(P["se_unpaired"], 2), "paired lo": pts(P["lo"]), "paired hi": pts(P["hi"]), "z": r(P["z"], 1),
    "r": r(P["corr"], 2), "sd diff": r(P["sd_diff"], 3),
    "fresh dpo": r(F["dpo"], 3), "fresh rise": pts(F["rise"]["mean"]), "fresh lo": pts(F["rise"]["lo"]), "fresh hi": pts(F["rise"]["hi"]),
    "fresh range lo": r(F["range_dpo"][0], 3), "fresh range hi": r(F["range_dpo"][1], 3),
    "boot sd": pts(B["sd_mean"], 2), "boot lo": r(B["pct_lo"], 3), "boot hi": r(B["pct_hi"], 3), "boot one": r(B["one"]["score"], 3),
    "boot distinct": str(B["one"]["distinct"]), "boot diff sd": pts(B["sd_diff"], 2),
    "sft seeds": ", ".join(r(x, 3) for x in S["SFT"]["scores"][1:]), "sft twin z": r(S["SFT"]["pairs"][0]["z"], 1).replace("-", "\u2212"),
    "mde 200": pts(W["dpo_twins"]["mde_200"]), "power 54": f"{round(100 * W['dpo_twins']['power_3pts_200'])}%",
    "n 3pts": str(W["dpo_twins"]["n_for_3pts"]), "miller": str(W["miller"]["n_for_3pts"]), "mde unpaired": pts(W["unpaired_one_answer"]["mde_200"]),
    "flip sft": f"{round(100 * d['flips']['sft']['significant'])}%", "flip dpo": f"{round(100 * d['flips']['dpo']['significant'])}%",
}
V = d["round1"]; T1 = V["shared_seeds"]["dpo_twins"]
want.update({   # review round 1
    "draws sd": pts(V["four_draws"]["sd"]), "draws z": r(V["four_draws"]["z_0885"], 1),
    "same-seed corr": r(T1["corr_same_seed"], 2), "other-seed corr": r(T1["corr_other_seed"], 2), "unshared sd": r(T1["sd_diff_unshared"], 3),
    "unshared mde": pts(T1["mde_200_unshared"]), "unshared n": str(round(T1["n_3pts_unshared"], -1)),
    "dpo-grpo unshared": r(V["shared_seeds"]["dpo_grpo"]["sd_diff_unshared"], 3), "pairing alone": "{:,}".format(round(V["paired_one_answer"]["dpo_twins"]["n_3pts"], -2)),
    "unpaired sd": r(V["unpaired_sd_requests"], 3), "sft seed sd": pts(V["seed_sd"]["sft"]), "sft seed sd clean": pts(V["seed_sd"]["sft_noise_removed"]),
    "dpo seed upper": pts(V["seed_sd"]["dpo_upper95"]), "random sets": pts(F["sd_random_sets_dpo"], 2), "fpc": r(F["fpc"], 3),
    "formula fpc": pts(F["formula_se_dpo_200"] * F["fpc"], 2), "sft noise": pts(V["seed_sd"]["sft_noise"], 2),
    "grpo upper": "about " + str(round(V["seed_sd"]["grpo_upper95"] * 100)) + " points", "k1 formula": r(V["paired_one_answer"]["formula"]["sd"], 3),
    "table unshared k1": r(V["design_table"][1]["sd"], 3), "table unshared k1 n": "{:,}".format(round(V["design_table"][1]["n_3pts"], -2)),
    "table unshared k1 mde": pts(V["design_table"][1]["mde_200"]), "table k1 mde": pts(V["design_table"][2]["mde_200"]),
    "wald cover": str(round(100 * V["wald_coverage_200"]["0.956"])) + "%", "cov lo": str(round(100 * V["wald_coverage_200"]["range_094_097"][0])) + " and", "sets sd": pts(F["sd_sets_dpo"]) + " points span",
    "breakdown 1": r(V["design_table"][1]["sd"] ** 2, 3), "breakdown 2": r(V["design_table"][2]["sd"] ** 2, 3), "breakdown 3": r(V["design_table"][4]["sd"] ** 2, 3),
    "draws plugin": pts(V["four_draws"]["p_range_plugin"]) + "%", "draws normal": pts(V["four_draws"]["p_range_normal"]) + "%", "draws beta": pts(V["four_draws"]["p_range_beta"]) + "%",
})
bad = [f"{k}: '{v}' not in the Reading tab" for k, v in want.items() if v not in text]
print("\n".join(bad) or f"all {len(want)} numbers found")
sys.exit(1 if bad else 0)

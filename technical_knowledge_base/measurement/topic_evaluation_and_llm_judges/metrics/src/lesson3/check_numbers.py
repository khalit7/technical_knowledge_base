"""Control check: the page's headline numbers, recomputed from out/*.json and found in the built page.
usage: python3 check_numbers.py  (after robin.py, robin_ll.py, score_guest.py and make_data.py)"""
import json, os, re, html
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, "out/robin.json"))); G = json.load(open(os.path.join(H, "out/guest.json")))
LL = json.load(open(os.path.join(H, "out/robin_ll.json"))); CW = json.load(open(os.path.join(H, "out/cube_why.json"))); HD = json.load(open(os.path.join(H, "out/hand.json")))
page = html.unescape(re.sub(r"<[^>]+>", " ", open(os.path.join(H, "../../index.html")).read()))
page = re.sub(r"\s+", " ", page).replace("\u2212", "-")
pt = lambda x: f"{x * 100:.1f}"; f3 = lambda x: f"{x:.3f}"
ch = R["chain"]; op = R["opening"]; gp = G["paired"]; ag = G["agree"]
claims = [
    pt(op["all3"]["sft_gain"]["diff"]), pt(op["all3"]["dpo_gain"]["diff"]), pt(op["wu"]["sft_gain"]["diff"]), pt(op["wu"]["dpo_gain"]["diff"]),
    pt(-op["all3"]["sft_minus_dpo"]["diff"]), pt(op["wu"]["sft_minus_dpo"]["diff"]),
    pt(R["gold_vs_grpo"]["strict"]["diff"]), pt(R["gold_vs_grpo"]["all3"]["diff"]), pt(R["gold_vs_grpo"]["lenient"]["diff"]),
    f3(G["models"]["base"]["em"]), f3(G["models"]["base"]["contains"]), f3(G["models"]["base"]["f1"]), f3(G["models"]["instruct"]["f1"]),
    pt(gp["em"]["diff"]), pt(gp["f1"]["diff"]), pt(gp["contains"]["diff"]), pt(gp["match_with"]["diff"]), pt(gp["f1"]["lo"]),
    str(ag["match_with"]["false_pass"]), str(ag["match_without"]["false_pass"]), str(ag["contains"]["false_pass"]),
    f3(ch["robin-sft"]["rl"]), f3(ch["robin-sft"]["rl_wrong"]), f3(ch["no brake, step 400"]["rl"]),
    f3(ch["robin-dpo"]["pass_hat"][3]), f3(ch["robin-grpo"]["pass_hat"][3]), f3(ch["robin-sft"]["naive_at"][3]),
    pt(R["paired"]["dpo_vs_grpo_pass_hat4"]["diff"]), f"{R['cube_fit']['max_abs_err']:.3f}",
    f3(LL["robin-sft"]["mean"]), f3(LL["robin-base"]["mean"]), f3(HD["dpo"]["f1"]), f3(HD["nb400"]["f1"]), f3(HD["edit"]["sim"]),
    f"{R['overlap_judge']['auc'] * 100:.0f}%", str(G["declines"]["n"]), str(G["declines"]["matcher_with_yes"]),
    f"{G['auc']['p_with'] * 100:.0f}%", f"{G['auc']['p_without'] * 100:.0f}%", pt(gp["reviewed"]["diff"]), pt(gp["reviewed"]["lo"]),
    str(ag["match_with"]["tp"]) + " of the " + str(ag["match_with"]["tp"] + ag["match_with"]["false_fail"]) + " right answers", str(ag["match_with"]["false_pass"]) + " of the " + str(ag["match_with"]["tn"] + ag["match_with"]["false_pass"]),
    f3(CW["robin-sft"]["req_cube"]), f3(CW["robin-sft"]["req_prod"]), str(CW["below_cube"]) + " of the 100",
]
bad = [c for c in claims if c.lstrip("-") not in page]
print(f"{len(claims)} numbers checked, {len(bad)} not found on the page: {bad}")

"""Checks that the measured numbers written in the page's prose and tables match data/l2_data.json and
data/worked_full.json (rounded as printed). Stdlib only. usage: python3 src/data/check_numbers.py   exit 1 on a mismatch."""
import json, os, re, html, sys
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "l2_data.json"))); w = json.load(open(os.path.join(H, "worked_full.json")))
page = open(os.path.join(H, "..", "..", "index.html")).read()
page = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", " ", page, flags=re.S))).replace("\u2212", "-")
N, C, K = d["noise"], d["comparisons"], d["criteria"]
want = []
def f(v, n): return f"{v:.{n}f}"
def comma(v): return f"{v:,}"
want += [comma(d["sparrow"]["weights"]), comma(d["sparrow"]["tokens"]), comma(d["sparrow"]["steps"])]
for r, v in d["recipes"].items():
    want += [comma(v["docs"]), f"{v['tokens'] / 1e6:,.1f}M", str(round(100 * v["epochs"])) + "%"]
for v in N["bpb_c4_domains"]["values"]: want.append(f(v, 4))
want += [f(N["bpb_c4_domains"]["mean"], 4), f(N["bpb_c4_domains"]["sd"], 4)]
for m in ["bpb_wikipedia", "bpb_fineweb_edu"]: want += [f(N[m]["mean"], 4), f(N[m]["sd"], 4)]
for t in ["hellaswag", "arc_easy", "piqa", "sciq"]: want += [f(N[t + "_acc"]["mean"], 4), f(N[t + "_acc"]["sd"], 4), f(N[t + "_pc"]["sd"], 4)]
for t in ["hellaswag", "arc_easy", "piqa"]: want.append(f(d["runs"]["fineweb"][0]["final"][t + "_acc"], 4))
want.append(f(d["runs"]["fineweb"][0]["final"]["sciq_acc"], 3))
for m in ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc", "hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]:
    want.append(f(abs(C["fineweb_vs_first_wet"][m]["gap_sd"]), 1))
for m in ["hellaswag_acc", "piqa_acc", "sciq_acc", "arc_easy_acc", "hellaswag_pc", "piqa_pc", "arc_easy_pc"]:
    want.append(f(abs(C["first_wet_vs_raw_wet"][m]["gap_sd"]), 1))
want.append(str(round(abs(C["first_wet_vs_raw_wet"]["bpb_c4_domains"]["gap_sd"]))) + " pooled spreads")
fv = C["fineweb_vs_first_wet"]
for m in ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu"]:
    want += [f(abs(fv[m]["diff"]), 4), f(fv[m]["sd_pooled"], 5)]
for m in ["hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"]:
    want += [f"{abs(fv[m]['diff']):.3g}".replace("e-05", "")[:4] if False else ("%.7f" % abs(fv[m]["diff"])).rstrip("0") if abs(fv[m]["diff"]) < 1e-4 else f"{abs(fv[m]['diff']):.3g}", f"{fv[m]['sd_pooled']:.3g}"]
want += [f(x, 3) for x in fv["bpb_wikipedia"]["va"] + fv["bpb_wikipedia"]["vb"]]
want += [f(x, 4) for x in fv["bpb_c4_domains"]["vb"]] + [f(fv["bpb_c4_domains"]["sd_b"], 4)]
rw = C["first_wet_vs_raw_wet"]["bpb_c4_domains"]; want += [f(rw["sd_b"], 4), f(rw["sd_pooled"], 4)]
want += [f(C["first_wet_vs_raw_wet"]["bpb_c4_domains"]["a"], 3), f(C["first_wet_vs_raw_wet"]["bpb_c4_domains"]["b"], 3)]
for t in ["hellaswag", "arc_easy", "piqa", "sciq", "lambada", "winogrande", "copa"]:
    k = K[t + "_acc"]; want += [f(k["monotonicity"], 3), f(k["snr"], 1), f(k["non_randomness"], 1)]
want += [f(K["sciq_pc"]["monotonicity"], 3), f(K["arc_easy_pc"]["monotonicity"], 3)]
c4 = w["c4_full"]; want += [comma(c4["docs"]), comma(c4["bytes"]), comma(c4["tokens"]), comma(round(c4["bits"]))]
s = w["sentence"]; want += [f(s["total_bits"], 1), str(s["bytes"]) + " bytes", f(s["bpb"], 3)]
# section 6: HellaSwag accuracy, 3 seeds x 8 evaluations, printed without the leading zero
import statistics as st
hs = [[e["hellaswag_acc"] for e in r["evals"]] for r in d["runs"]["fineweb"]]
want += [f"{v:.4f}"[1:] for row in hs for v in row]
want += [f"{st.mean(c):.4f}"[1:] for c in zip(*hs)] + [f"{st.stdev(c):.4f}"[1:] for c in zip(*hs)]
# round 3: per-recipe spreads quoted in section 5, within-measure ranges in section 4, last-5 spread in section 6
want += [f"{fv['sciq_acc']['sd_b']:.4f}", f"{fv['sciq_acc']['sd_a']:.4f}", f"{fv['piqa_acc']['sd_b']:.4f}", f"{fv['piqa_acc']['sd_a']:.4f}"]
want += [f(abs(fv[m]["gap_fw_sd"]), 1) for m in ["piqa_acc", "sciq_acc"]]
# rng = lambda m: max(sum(r["final"][m] for r in d["runs"][k]) / len(d["runs"][k]) for k in d["runs"]) - min(sum(r["final"][m] for r in d["runs"][k]) / len(d["runs"][k]) for k in d["runs"])
# round 4: section 4's pooled-spread walk
want += [f(fv["bpb_c4_domains"]["sd_a"], 4), f(fv["bpb_c4_domains"]["sd_pooled"], 4)]
sd8 = [st.stdev(c) for c in zip(*hs)]; want.append(f"{st.mean(sd8[-5:]):.5f}")
bad = [x for x in want if x not in page]
print(f"numbers checked {len(want)}, missing {len(bad)}"); [print("  not on page:", x) for x in bad]
sys.exit(1 if bad else 0)

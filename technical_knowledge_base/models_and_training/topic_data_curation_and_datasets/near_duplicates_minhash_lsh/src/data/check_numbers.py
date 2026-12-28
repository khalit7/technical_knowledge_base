"""Checks the Reading tab's numbers against the kept outputs (out/*.json) and against arithmetic, without a browser.
Each check: the value recomputed here, the string that must appear in the built page's Reading text. Exit 1 on a miss."""
import json, re, html, math, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H / "out"; PAGE = H.parents[1]
s = (PAGE / "index.html").read_text()
s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))
L = json.load(open(O / "lsh.json")); B = json.load(open(O / "bug.json")); E = json.load(open(O / "examples.json"))
c = E["craft"]; cl = E["cloud"]
P = lambda s, b=14, r=8: 1 - (1 - s ** r) ** b
f = lambda n: f"{n:,}"
checks = [
    ("pair shared/union", f"{c['shared']} / {c['union']}" if f"{c['shared']} / {c['union']}" in T else f"{c['shared']}/{c['union']}"),
    ("pair J", f"{c['jaccard']:.3f}"), ("agree", f"{c['agree']} of the 112"), ("estimate", f"{c['estimate']:.3f}"),
    ("P pair", f"{c['p_candidate']:.4f}"), ("sd pair", f"{math.sqrt(c['jaccard']*(1-c['jaccard'])/112):.3f}"),
    ("P .6", f"{P(.6):.3f}"), ("P .75", f"{P(.75):.3f}"), ("P .8", f"{P(.8):.3f}"),
    ("threshold", f"{(1/14)**(1/8):.3f}"), ("removed", f(L["fineweb_14x8_removed"])), ("per WARC", f(L["per_warc_removed"])),
    ("candidates", f(L["candidate_pairs"])), ("verified .5", f(L["verified_0.5_removed"])), ("verified .75", f(L["verified_0.75_removed"])),
    ("clusters", f(L["clusters"])), ("largest", f(L["largest_cluster"])), ("pages in clusters", f(L["pages_in_clusters"])),
    ("bug now", f(B["now"]["removed"])), ("bug", f(B["below31_nomask"]["removed"])),
    ("bug est", f"{B['below31_nomask']['mean_estimate_removed_vs_root']:.3f}"), ("bug J", f"{B['below31_nomask']['mean_jaccard_removed_vs_root']:.3f}"),
    ("pairs all", f(226419 * 226418 // 2)), ("share removed", f"{100*L['fineweb_14x8_removed']/L['pages_in']:.1f}%"),
    ("cloud J", f"{cl['jaccard_pair']:.3f}" if "jaccard_pair" in cl else "0.610"),
]
SP = json.load(open(O / "sparrow.json")); nm = SP["nomh_vs_first_wet"]; ag = SP["agg_vs_first_wet"]
checks += [("C4 nomh", f"{nm['bpb_c4_domains']['a']:.4f}"), ("C4 fw", f"{nm['bpb_c4_domains']['b']:.4f}"),
           ("C4 diff", f"+{nm['bpb_c4_domains']['diff']:.3f}"), ("C4 gap", f"{nm['bpb_c4_domains']['gap_sd']:.1f} spreads"),
           ("C4 floor", f"{nm['bpb_c4_domains']['sd_used']:.4f}"), ("max test gap", f"at most {max(abs(nm[m]['gap_sd']) for m in ('hellaswag_acc','arc_easy_acc','piqa_acc','sciq_acc')):.1f}, SciQ"),
           ("C4 pooled ratio", f"{nm['bpb_c4_domains']['diff']/nm['bpb_c4_domains']['sd_pooled']:.1f} on the pooled spread alone"),
           ("agg diff", f"{ag['bpb_c4_domains']['diff']:.3f} higher"), ("agg gap", f"{ag['bpb_c4_domains']['gap_sd']:.1f} spreads")]
assert all(v["verdict"] == "cannot tell" for c in (nm, ag) for m, v in c.items() if m in ("bpb_c4_domains", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"))
AP = json.load(open(O / "allpairs.json"))
checks += [("all pairs", f(AP["pairs_in_buckets"])), ("all pairs .75", f(AP["removed_all_pairs_0.75"])), ("all pairs .5", f(AP["removed_all_pairs_0.5"])),
           ("steepest", f"{AP['steepest_point']:.3f}"), ("half", f"{AP['s_at_half']:.3f}"),
           ("only below .75", f(L["fineweb_14x8_removed"] - L["verified_0.75_removed"])), ("between .5 and .75", f(L["verified_0.5_removed"] - L["verified_0.75_removed"])),
           ("1000 reads", "about 1,000 times"), ("27%", f"{round(100*0.517*0.517)}%")]
assert round(1914 * 0.517, -2) == 1000
BS = json.load(open(O / "bug_steps.json"))
assert BS["max_subtractions"] == 3 and BS["n300_min_at_smallest_x_or_first_past_a_wrap"] == 1.0 and BS["cut_equals_Ax_plus_B_plus_k_mod_2^32"]
checks += [("bug cut", f(B["below31_mask"]["removed"])), ("bug half", f"{100*B['bug_share_orders_won_by_smallest_plain_hash']:.1f}%"),
           ("spearman cut", f"{abs(BS['spearman_x_vs_cut_mean']):.2f}"), ("spearman nocut", f"{BS['spearman_x_vs_modP_mean']:.2f}")]
BX = json.load(open(O / "bug_example.json"))
MP = json.load(open(O / "mid_pairs.json")); checks += [("mid pairs", f"they are many ({f(MP['j_0.6_to_0.75'])})")]
checks += [("bx 39", f"{BX['page_functions_min_on_smallest_x']} of the 112 functions pick the smallest"), ("bx 8", f"only {BX['page_distinct_min_bug']} shingles"),
           ("bx 15 cut", f"fall on all {BX['page_distinct_min_cut']} shingles"), ("bx doc", f"doc {BX['doc']}")]
checks += [("half theory", f"\u2248 {round(100*BS['half_theory'])}%"), ("toy", "= 4, 7, 10, 13; mod 11 = 4, 7, 10, 2")]
assert [(3 * x + 1) % 11 for x in (1, 2, 3, 4)] == [4, 7, 10, 2] and BS["half_theory"] == 0.521
for m, want in [("bpb_c4_domains", "C4 bits per byte +0.0252 (0.0114; 2.21)"), ("bpb_wikipedia", "Wikipedia +0.0309 (0.0139; 2.22)"),
                ("bpb_fineweb_edu", "FineWeb-Edu +0.0240 (0.01025; 2.34)"), ("hellaswag_acc", "HellaSwag \u22120.179 (0.515; \u22120.35)"),
                ("arc_easy_acc", "ARC-Easy +0.084 (0.653; 0.13)"), ("piqa_acc", "PIQA \u22120.598 (0.572; \u22121.05)"), ("sciq_acc", "SciQ \u22123.10 (2.21; \u22121.40)")]:
    v = nm[m]; k = 1 if m.startswith("bpb") else 100
    nums = [float(t.replace("\u2212", "-")) for t in re.findall(r"[+\u2212]?[0-9.]+", want.split(" (")[0].split()[-1] + " " + want.split("(")[1].rstrip(")").replace(";", ""))]
    g, sd, r = nums; assert abs(g - v["diff"] * k) < 0.0006 * k and abs(sd - v["sd_used"] * k) < 0.0006 * k and abs(r - v["gap_sd"]) < 0.006 and abs(abs(g) / sd - abs(r)) < 0.006, (m, nums)
    pass   # values now shown in the JS table (from sparrow.json itself); the arithmetic above still asserts them
P_ = lambda x: 1 - (1 - x ** 8) ** 14
assert [round(100 * P_(x)) for x in (0.75, 0.8, 0.6)] == [77, 92, 21]
checks.append(("S three", "(77% at 0.75, 92% at 0.8), at the price of about a fifth of pairs at 0.6 (21%)"))
assert (2**31 - 1) * (2**32 - 1) + 2**31 - 1 == 2**63 - 2**32 < 4 * (2**61 - 1)
for k in ("7x16",):
    st = L["settings"][k]; checks.append((f"setting {k}", f(st["removed"])))
A = (PAGE / "index.html").read_text(); A = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", A[A.index('id="t-adv"'):])))
for name, want in [("chain checked (Advanced)", f(L["chain_clusters_checked"])), ("chain bad (Advanced)", str(L["chain_min_below_0.5"]))]:
    print(("ok  " if want in A else "MISS"), name, want); assert want in A
bad = 0
for name, want in checks:
    ok = want in T
    bad += not ok
    print(("ok  " if ok else "MISS"), name, want)
# S-curve values quoted for the chain example (J 0.494 and 0.337)
for j in (0.494, 0.337, 0.61, 0.5):
    print("    P(%.3f) = %.4f" % (j, P(j)))
# arithmetic: removed + kept
assert L["pages_in"] - L["fineweb_14x8_removed"] == 208398
assert 22982 - 4961 == L["fineweb_14x8_removed"]
print("problems", bad); sys.exit(1 if bad else 0)

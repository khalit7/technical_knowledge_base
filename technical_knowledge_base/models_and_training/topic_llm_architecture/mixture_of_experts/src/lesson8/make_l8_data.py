"""make_l8_data.py: the lesson's figure data (parts/22_js_l8_data.js, window.L8D) and every number its text quotes (out/prose.json, filled into
@@key@@ by build.sh), from the recorded outputs in out/. Exact decimals (half-up) for printed numbers."""
import json, os, glob
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
def q(v, d): return str(Decimal(repr(v)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
def pct(v, d=0): return q(v * 100, d) + "%"
def mn(s): return s.replace("-", "\u2212")
def com(n): return f"{n:,}"
P, D = {}, {}
VERDICTS = ["bias_verdict", "fine_verdict", "shared_verdict", "long_verdict", "long_recap", "d_moe_wide"]
# robin's work
rc = json.load(open(os.path.join(O, "robin_cost.json")))
h = rc["hand"]; P.update(rc_total=q(rc["per_token"]["total"] / 2 / 1e6, 1), rc_ffn=pct(rc["ffn_share"]), rc_attn=pct(rc["attn_share"]), rc_head=pct(rc["head_share"]),
                        rc_ffn_hand=pct(h["ffn"] / sum(h.values())))
D["cost"] = dict(ffn=rc["ffn_share"], attn=rc["attn_share"], head=rc["head_share"])
# toy and code
toy = json.load(open(os.path.join(O, "toy.json"))); D["toy"] = toy["tokens"]; D["experts"] = toy["experts"]
mc = json.load(open(os.path.join(O, "moe_code.json")))
P.update(code_the=", ".join(q(v, 2) for v in mc["toy"]["the"]), code_dog=", ".join(q(v, 2) for v in mc["toy"]["dog"]), code_diff="1 × 10<sup>−7</sup>" if mc["max_diff_vs_tiny_gpt"] < 1.5e-7 else str(mc["max_diff_vs_tiny_gpt"]))
# wren runs
runs = {}
for f in sorted(glob.glob(os.path.join(O, "runs/*.json"))):
    r = json.load(open(f)); runs.setdefault(r["variant"], []).append(r)
D["runs"] = {}
for v, rs in runs.items():
    rs.sort(key=lambda r: r["seed"]); ls = [r["heldout"] for r in rs]; m = sum(ls) / len(ls)
    P[f"l_{v}"] = q(m, 3); P[f"sp_{v}"] = q(max(ls) - min(ls), 3); P[f"n_{v}"] = str(len(ls))
    P[f"t_{v}"] = q(sum(r["train_s"] for r in rs) / len(rs), 0)
    g = rs[0]["params"]; P[f"p_{v}"] = com(g["total"]); P[f"a_{v}"] = com(g["active"]); P[f"pm_{v}"] = q(g["total"] / 1e6, 1); P[f"am_{v}"] = q(g["active"] / 1e6, 1)
    P[f"lo_{v}"] = q(min(ls), 3); P[f"hi_{v}"] = q(max(ls), 3)
    D["runs"][v] = dict(losses=ls, mean=m, total=g["total"], active=g["active"])
    if "heldout_load" in rs[0]:
        D["runs"][v]["load"] = [r["heldout_load"] for r in rs]
        D["runs"][v]["busiest_steps"] = [[[s, max(b)] for s, L in r["loads"] for b in [max(L, key=max)]] for r in rs]
        nE = len(rs[0]["heldout_load"][0]); tot = sum(len(r["heldout_load"]) * nE for r in rs)
        busiest = [max(b) for r in rs for b in r["heldout_load"]]; low = [x for r in rs for b in r["heldout_load"] for x in b]
        P[f"busy_max_{v}"] = pct(max(busiest)); P[f"busy_min_{v}"] = pct(min(busiest)); P[f"low_min_{v}"] = pct(min(low), 1)
        P[f"dead_{v}"] = str(sum(x < 0.01 for x in low)); P[f"cells_{v}"] = str(tot)
        P[f"zero_{v}"] = str(sum(x < 0.001 for x in low)); P[f"exact0_{v}"] = str(sum(x == 0 for x in low))   # under 0.1%; exactly none
        st0 = [max(r["loads"][0][1][i]) for r in rs for i in range(len(r["loads"][0][1]))]
        P[f"busy0_lo_{v}"] = pct(min(st0)); P[f"busy0_hi_{v}"] = pct(max(st0))
        s500 = [max(L[1][i]) for r in rs for L in r["loads"] if L[0] == 500 for i in range(len(L[1]))]
        if s500: P[f"busy500_hi_{v}"] = pct(max(s500))
        s50 = [max(L[1][i]) for r in rs for L in r["loads"] if L[0] == 50 for i in range(len(L[1]))]
        if s50: P[f"busy50_lo_{v}"] = pct(min(max(max(b) for L in r["loads"] if L[0] == 50 for b in L[1]) for r in rs)); P[f"busy50_hi_{v}"] = pct(max(s50))   # each run's busiest expert at step 50: lowest and highest of the runs
        st0r = [[round(max(b), 4) for b in r["loads"][0][1]] for r in rs]; P[f"step0_sig_{v}"] = json.dumps(st0r)   # to compare runs with the same seeds
if "base" in runs and "wide" in runs:
    g = runs["base"][0]["params"]; w = runs["wide"][0]["params"]; m = runs.get("moe_aux", [None])[0]
    P.update(ffn_base=com(g["ffn_dense"] // 6), ffn_wide=com(w["ffn_dense"] // 6))
    if m: P.update(ffn_moe=com(m["params"]["moe_experts"] // 6), ffn_moe_act=com(m["params"]["moe_experts"] // 6 // 4), rout=com(m["params"]["router"] // 6))
    if m:   # section 5's table: feed-forward weights read and multiply-adds per block, for 1 token and for 256 (router left out; each weight is one multiply-add per token that uses it)
        def mm(x): return (q(x / 1e6, 0) if x >= 1e7 else q(x / 1e6, 2)) + " M"
        fb, fw, fm = g["ffn_dense"] // 6, w["ffn_dense"] // 6, m["params"]["moe_experts"] // 6; fa = fm * 2 // 8
        for n, r1, r256, act in (("base", fb, fb, fb), ("moe", fa, fm, fa), ("wide", fw, fw, fw)):
            P.update({f"rt_{n}_r1": mm(r1), f"rt_{n}_m1": mm(act), f"rt_{n}_r256": mm(r256), f"rt_{n}_m256": mm(act * 256)})
if "moe_none" in runs and "moe_aux" in runs:
    b = runs["moe_none"][0]["heldout_load"][-1]; P.update(none0_busy=pct(max(b)), none0_zero={1:"one",2:"two",3:"three",4:"four"}.get(sum(x < 0.001 for x in b), str(sum(x < 0.001 for x in b))), none0_exact0={1:"one",2:"two",3:"three"}.get(sum(x == 0 for x in b), str(sum(x == 0 for x in b))),
             none0_max=pct(max(max(bb) for bb in runs["moe_none"][0]["heldout_load"])))
    P["step0_same"] = "yes" if P.get("step0_sig_moe_none") == P.get("step0_sig_moe_aux") == P.get("step0_sig_moe_bias") else "NO"
    P["gap_none"] = q(float(q(D["runs"]["moe_none"]["mean"], 3)) - float(q(D["runs"]["moe_aux"]["mean"], 3)), 3)
def cmpv(a, b):
    """(difference a - b, larger of the two spreads, whether the difference is larger than that spread) for two variants' means."""
    ra, rb = D["runs"][a], D["runs"][b]; d = float(q(ra["mean"], 3)) - float(q(rb["mean"], 3)); sp = max(max(ra["losses"]) - min(ra["losses"]), max(rb["losses"]) - min(rb["losses"]))
    return d, sp, abs(d) > sp   # d from the means as shown, so the page's subtraction checks
R_ = D["runs"]
if "moe_aux" in R_ and "wide" in R_:
    d, sp, real = cmpv("moe_aux", "wide"); P["d_moe_wide"] = q(abs(d), 3)
if "moe_bias" in R_ and "moe_aux" in R_:
    d, sp, real = cmpv("moe_bias", "moe_aux")
    P["bias_verdict"] = ("The difference, " + q(abs(d), 3) + ", is not larger than both spreads, so at this size bias balancing did as well as the loss, no better; its authors found it better on far larger models." if not real else
                         ("Bias balancing did better here, by " if d < 0 else "Bias balancing did worse here, by ") + q(abs(d), 3) + ", more than the spread between runs.")
if "fine" in R_ and "moe_aux" in R_:
    d, sp, real = cmpv("fine", "moe_aux")
    P["fine_verdict"] = ("Against " + P["l_moe_aux"] + " with 8 experts, that is " + ("better" if d < 0 else "worse") + " by " + q(abs(d), 3) + (", more than both spreads (up to " + q(sp, 3) + ")." if real else ", not more than both spreads (up to " + q(sp, 3) + "): no difference we can claim."))
if "fine_shared" in R_ and "fine" in R_:
    d, sp, real = cmpv("fine_shared", "fine"); d2, sp2, real2 = cmpv("fine_shared", "moe_aux")
    P["shared_verdict"] = (("Against " + P["l_fine"] + " for the 16 experts without it, that is " + ("better" if d < 0 else "worse") + " by " + q(abs(d), 3) + ", more than both spreads (up to " + q(sp, 3) + ")")
                           if real else ("Against " + P["l_fine"] + " for the 16 experts without it, the difference (" + q(abs(d), 3) + ") is not more than both spreads (up to " + q(sp, 3) + "): at this size, no gain we can claim from the shared expert")) + \
                          ("; both are " + ("better" if d2 < 0 else "worse") + " than the 8 plain experts. Its work is the same (3 of 16 routed plus the shared one); it stores one more expert per block." )
if all(k in R_ for k in ("wide_150m", "moe_aux_150m", "base_150m")):
    d, sp, real = cmpv("moe_aux_150m", "wide_150m"); d2, _, _ = cmpv("base_150m", "moe_aux_150m")
    P["long_verdict"] = ("Held-out loss: wren as built " + P["l_base_150m"] + ", the MoE " + P["l_moe_aux_150m"] + ", the wide wren " + P["l_wide_150m"] + ". " +
                         ("The two still tie: the difference, " + q(abs(d), 3) + ", is within the spread between runs (" + q(sp, 3) + ")." if not real else
                          ("The wide wren now leads by " if d > 0 else "The MoE now leads by ") + q(abs(d), 3) + ", more than the spread between runs (" + q(sp, 3) + ").") +
                         " The MoE's lead over wren as built is " + q(d2, 3) + ". Two sizes of training are a small sample; at 2 billion learned numbers, DeepSeekMoE's authors likewise found their MoE just behind a dense model of the same total size, which they take as \"the upper bound of MoE models\".")
    P["long_recap"] = "at 50 million tokens, and " + ("still tied" if not real else ("trailed by " if d > 0 else "led by ") + q(abs(d), 3)) + " at 150 million"
# OLMoE
ot = os.path.join(O, "olmoe_topics.json")
if os.path.exists(ot):
    t = json.load(open(ot)); D["olmoe"] = t
    names = ["same token, same topic", "same token, different topic", "different token, same topic", "different token, different topic"]
    for i, n in enumerate(names):
        rs = [L["pairs"][n]["rate"] for L in t["layers"]]
        P[f"ol_{i}_lo"] = pct(min(rs)); P[f"ol_{i}_hi"] = pct(max(rs)); P[f"ol_{i}_mean"] = pct(sum(rs) / len(rs))
    P.update(ol_tokens=com(t["tokens"]), ol_articles=com(t["articles"]), ol_types=com(t["types"]))
    b = [L["balanced"] for L in t["layers"]]
    P.update(olb_across_lo=pct(min(x["across_topics"] for x in b)), olb_across_hi=pct(max(x["across_topics"] for x in b)),
             olb_within_lo=pct(min(x["within_topic"] for x in b)), olb_within_hi=pct(max(x["within_topic"] for x in b)), olb_types=com(b[0]["types"]))
    om = json.load(open(os.path.join(O, "olmoe_route_meta.json"))); P.update(ol_seconds=q(om["seconds"], 0))
    Ls = t["layers"]; first, last = Ls[0], Ls[-1]
    for tag, Lx in (("first", first), ("last", last)):
        for i, n in enumerate(names):
            P[f"ol_{tag}_{i}"] = pct(Lx["pairs"][n]["rate"])
    pu = [L["purity"] for L in Ls]
    early = pu[:5]; late = pu[5:]
    P.update(olp_early_max=str(max(x["pure"] for x in early)), olp_early_tok=pct(max(x["pure_tokens"] for x in early)),
             olp_late_lo=str(min(x["pure"] for x in late)), olp_late_hi=str(max(x["pure"] for x in late)),
             olp_late_tok=pct(max(x["pure_tokens"] for x in late)), olp_busy_lo=str(min(x["experts"] for x in pu)), olp_busy_hi=str(max(x["experts"] for x in pu)),
             olp_shuf_pure=str(int(max(x["shuffled_pure"] for x in pu))), olp_shuf_max=pct(max(x["shuffled_max"] for x in pu)))
    tp = last["purity"]["top"]; topics = om["topics"]
    vocab = json.load(open(os.path.expanduser("~/kb_data/llm_architecture/l8/olmoe/tokenizer.json")))["model"]["vocab"]; inv = {v: k for k, v in vocab.items()}
    show = lambda i: "\u201c" + inv[i].replace("\u0120", " ").strip() + "\u201d"
    P.update(olx_expert=str(tp["expert"]), olx_topic=topics[tp["topic"]], olx_tokens=com(tp["tokens"]), olx_share=pct(tp["share"]),
             olx_token_only=pct(tp["token_only"]), olx_of_topic=pct(tp["of_topic"]), olx_common=", ".join(show(c[0]) for c in tp["common"][:4]))
    sb = max(Ls, key=lambda L: L["pairs"]["different token, same topic"]["rate"]); bg = sb["biggest"]
    P.update(ols_block=str(sb["layer"]), olm_expert=str(bg["expert"]), olm_topic=topics[bg["topic"]], olm_share_all=pct(bg["share_all"]),
             olm_topic_share=pct(bg["topic_share"]), olm_first_topic=pct(bg["first_topic"]), olm_top8_topic=pct(bg["top8_topic"]), olm_top8_other=pct(bg["top8_other"]), olm_load=pct(bg["load"], 1), olm_load_x=q(bg["load"] * 64, 1), olm_busiest_first=pct(sb["busiest_share"]), olm_busiest_expert=str(sb["busiest_expert"]), ol_even8=pct(1 / 64, 1))
    for i, n in enumerate(names): P[f"ol_mid_{i}"] = pct(sb["pairs"][n]["rate"])
    P.update(olx_top8_topic=pct(tp["top8_topic"]), olx_top8_other=pct(tp["top8_other"]))
    for L in Ls:
        L["purity"]["top"]["common_text"] = [inv[c[0]].replace("\u0120", " ") for c in L["purity"]["top"]["common"]]
# the balancing loss as logged at the end of training (average over the 6 blocks of the last batch), moe_aux runs
if "moe_aux" in runs:
    ends = [r["rows"][-1][2] for r in runs["moe_aux"]]; P.update(auxend_lo=q(min(ends), 3), auxend_hi=q(max(ends), 3))
if "olmoe" in D:
    cs = sorted((L["pairs"]["different token, different topic"]["rate"], L["layer"]) for L in D["olmoe"]["layers"])
    rest = [c for c, l in cs if l not in (6, 7)]; P.update(ctl_rest_lo=pct(min(rest), 1), ctl_rest_hi=pct(max(rest), 1),
        ctl_6=pct(next(c for c, l in cs if l == 6), 1), ctl_7=pct(next(c for c, l in cs if l == 7), 1))
for k in VERDICTS:
    P.setdefault(k, "PENDING")
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(H, "../parts/22_js_l8_data.js"), "w").write("// written by src/lesson8/make_l8_data.py from src/lesson8/out/; do not edit by hand\nwindow.L8D=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(P), "numbers;", ", ".join(f"{v}: {len(r)}" for v, r in runs.items()))

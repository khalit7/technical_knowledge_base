"""make_l10_data.py: writes ../parts/22_js_l10_data.js (window.L10D, the figures' data) and out/prose.json (every number the page's text
prints as @@key@@) from the recorded outputs in out/ and ../inputs/configs.json. Run by ../build.sh; do not edit its outputs by hand.
Numbers are printed with exact decimal rounding (half up), as the course's other data scripts do."""
import json, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")


def rd(x, n=3):
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def pct(x):
    return str(Decimal(repr(float(x) * 100)).quantize(Decimal(1), rounding=ROUND_HALF_UP)) + "%"


def load(name):
    p = os.path.join(O, name)
    return json.load(open(p)) if os.path.exists(p) else None


P, D = {}, {}

# ---- the copying test on three public models
three = {}
for w in ("pythia", "mamba", "granite"):
    j = load(f"copy_three_{w}.json")
    if j:
        m = j["models"][0]; three[w] = dict(name=m["name"], copy=[dict(L=c["L"], acc=c["acc"], acc_each=c["acc_each"], first=c["first"], second=c["second"]) for c in m["copy"]])
        k = dict(pythia="py", mamba="ma", granite="gr")[w]
        for c in m["copy"]:
            P[f"{k}_c{c['L']}"] = pct(c["acc"]); P[f"{k}_c{c['L']}_loss"] = rd(c["second"], 2); P[f"{k}_c{c['L']}_first"] = rd(c["first"], 1)
D["three"] = three

# ---- memory sums
cm = load("cache_math.json"); D["cache"] = cm

# ---- the wren runs
NAMES = dict(attn="all attention", gate="all fixed-size", r4="1 in 4", r8mid="1 in 8, block 5", r8last="1 in 8, block 8", r8first="1 in 8, block 1")
wren = {}
for name in NAMES:
    runs = []
    for s in (0, 1, 2):
        j = load(f"runs/{name}_s{s}.json")
        if j: runs.append(dict(seed=s, heldout=j["heldout"], params=j["params"], train_s=j["train_s"], pattern=j["pattern"]))
    if runs:
        wren[name] = dict(label=NAMES[name], pattern=runs[0]["pattern"], runs=runs)
        hs = [r["heldout"] for r in runs]
        P[f"ho_{name}"] = rd(sum(hs) / len(hs)); P[f"ho_{name}_lo"] = rd(min(hs)); P[f"ho_{name}_hi"] = rd(max(hs)); P[f"ho_{name}_sp"] = rd(max(hs) - min(hs))
        P[f"par_{name}"] = f"{runs[0]['params']:,}"; P[f"n_{name}"] = str(len(runs))
probe = load("wren_probe10.json")
if probe:
    for name in wren:
        rs = [probe["runs"].get(f"{name}_s{s}") for s in (0, 1, 2)]; rs = [r for r in rs if r]
        if not rs: continue
        W = wren[name]; W["probe"] = rs
        nd = {}
        for r in rs:
            for n in r["names"]: nd.setdefault(n["d"], []).append(n)
        W["names"] = [dict(d=d, benefit=sum(x["benefit"] for x in v) / len(v), lo=min(x["benefit"] for x in v), hi=max(x["benefit"] for x in v),
                           seen=sum(x["seen"] for x in v) / len(v), control=sum(x["control"] for x in v) / len(v)) for d, v in sorted(nd.items())]
        for n in W["names"]:
            P[f"nb_{name}_{n['d']}"] = rd(n["benefit"], 2); P[f"nb_{name}_{n['d']}_lo"] = rd(n["lo"], 2); P[f"nb_{name}_{n['d']}_hi"] = rd(n["hi"], 2)
            P[f"ns_{name}_{n['d']}"] = rd(n["seen"], 2); P[f"nc_{name}_{n['d']}"] = rd(n["control"], 2)
        rnd = [c["acc"] for r in rs for c in r["random"]]; P[f"rnd_{name}_max"] = pct(max(rnd))
        cp = {}
        for r in rs:
            for c in r["copy"]: cp.setdefault(c["L"], []).append(c)
        W["story"] = [dict(L=L, first=sum(c["first_acc"] for c in v) / len(v), second=sum(c["acc"] for c in v) / len(v)) for L, v in sorted(cp.items())]
        for c in W["story"]:
            P[f"st_{name}_{c['L']}_first"] = pct(c["first"]); P[f"st_{name}_{c['L']}_second"] = pct(c["second"])
        sp = [r["split"] for r in rs]
        P[f"seen_{name}"] = rd(sum(x["seen"] for x in sp) / len(sp)); P[f"new_{name}"] = rd(sum(x["new"] for x in sp) / len(sp)); P["share_seen"] = pct(sp[0]["share_seen"])
        P[f"seen_{name}_lo"] = rd(min(x["seen"] for x in sp)); P[f"seen_{name}_hi"] = rd(max(x["seen"] for x in sp))
    allr = [c["acc"] for nm in wren if "probe" in wren[nm] for r in wren[nm]["probe"] for c in r["random"]]
    if allr: P["rnd_all_max"] = pct(max(allr))
D["wren"] = wren
mean = lambda k: sum(r["heldout"] for r in wren[k]["runs"]) / len(wren[k]["runs"])
spread = lambda k: max(r["heldout"] for r in wren[k]["runs"]) - min(r["heldout"] for r in wren[k]["runs"])
if all(k in wren for k in ("gate", "r4", "r8mid")):
    P["gap_r4_gate"] = rd(mean("gate") - mean("r4")); P["sp_max3"] = rd(max(spread(k) for k in ("gate", "r4", "r8mid")))
    P["gap_r8_r4"] = rd(abs(mean("r8mid") - mean("r4")))
P["nd_first"] = "16"
if all(k in wren for k in ("r8first", "r8mid", "r8last")):
    P["gap_first_mid"] = rd(mean("r8first") - mean("r8mid")); P["sp_r8"] = rd(max(spread(k) for k in ("r8first", "r8mid", "r8last")))

# ---- published ratios and patterns
cfg = json.load(open(os.path.join(H, "../inputs/configs.json")))
D["configs"] = {k: dict(pattern=v["pattern"], n=v["n"], n_attn=v["n_attn"], attn=v["attn_blocks_1based"]) for k, v in cfg.items()}
# Kimi Linear (arXiv 2510.26692) Table 1, validation perplexity by KDA:MLA ratio (read from the saved paper text; 0:1 = all attention)
D["kimi"] = [dict(ratio="0:1", share=1.0, ppl=5.77), dict(ratio="1:1", share=0.5, ppl=5.66), dict(ratio="3:1", share=0.25, ppl=5.65),
             dict(ratio="7:1", share=0.125, ppl=5.70), dict(ratio="15:1", share=0.0625, ppl=5.82)]

# ---- what the attention layers do: wren 1 in 4 and Granite
if probe and "r4" in wren and "probe" in wren["r4"]:
    rs = wren["r4"]["probe"]; base = [r["names"][[n["d"] for n in r["names"]].index(128)]["benefit"] for r in rs]
    P["r4_nb128"] = rd(sum(base) / len(base), 2)
    best = [r["headoff"]["best"]["benefit128"] for r in rs]; rnd = [x["benefit128"] for r in rs for x in r["headoff"]["random"]]
    P["r4_off_best"] = rd(sum(best) / len(best), 2); P["r4_off_best_lo"] = rd(min(best), 2); P["r4_off_best_hi"] = rd(max(best), 2)
    rs_sorted = sorted(rnd); P["r4_off_rand_lo"] = rd(rs_sorted[0], 2); P["r4_off_rand_hi"] = rd(rs_sorted[-1], 2); P["r4_off_rand_med"] = rd(rs_sorted[len(rs_sorted) // 2], 2)
    bl = [r["headoff"]["best"]["loss500"] for r in rs]; rl = sorted(x["loss500"] for r in rs for x in r["headoff"]["random"]); l5 = [r["loss500"] for r in rs]
    P["r4_l500"] = rd(sum(l5) / len(l5)); P["r4_off_best_l500"] = rd(sum(bl) / len(bl)); P["r4_off_rand_l500_lo"] = rd(rl[0]); P["r4_off_rand_l500_hi"] = rd(rl[-1])
    # removing one block: attention blocks (4 and 8) against fixed-size blocks 2 to 7 (blocks 1 is the first; reported apart)
    rm = {}
    for r in rs:
        for x in r["remove"]: rm.setdefault(x["block"], []).append(x)
    D["r4_remove"] = [dict(block=b, kind=v[0]["kind"], loss500=sum(x["loss500"] for x in v) / len(v), benefit128=sum(x["benefit128"] for x in v) / len(v),
                           lo=min(x["benefit128"] for x in v), hi=max(x["benefit128"] for x in v)) for b, v in sorted(rm.items())]
    mid = [x for x in D["r4_remove"] if x["kind"] != "a" and x["block"] >= 2]          # fixed-size blocks 3, 5, 6, 7
    P["r4_mid_nb_lo"] = rd(min(x["benefit128"] for x in mid), 2); P["r4_mid_nb_hi"] = rd(max(x["benefit128"] for x in mid), 2)
    P["r4_mid_l500_lo"] = rd(min(x["loss500"] for x in mid)); P["r4_mid_l500_hi"] = rd(max(x["loss500"] for x in mid))
    for x in D["r4_remove"]:
        P[f"r4_rm{x['block'] + 1}_nb"] = rd(x["benefit128"], 2); P[f"r4_rm{x['block'] + 1}_l500"] = rd(x["loss500"])
    sc = {}
    for r in rs:
        for li, v in r["name_heads"].items(): sc.setdefault(li, []).append(v["score"])
    D["r4_heads"] = {li: v for li, v in sc.items()}
    D["r4_headoff"] = [dict(seed=s, base=base[i], best=rs[i]["headoff"]["best"], random=rs[i]["headoff"]["random"]) for i, s in enumerate((0, 1, 2)[:len(rs)])]
    tops = [max(max(v["score"]) for v in r["name_heads"].values()) for r in rs]; P["r4_top_lo"] = pct(min(tops)); P["r4_top_hi"] = pct(max(tops))
# removal in the 1-in-8 wren with attention at block 5: the clean comparison (one attention layer, in the middle)
if probe and "r8mid" in wren and "probe" in wren["r8mid"]:
    rs = wren["r8mid"]["probe"]; rm = {}
    for r in rs:
        for x in r["remove"]: rm.setdefault(x["block"], []).append(x)
    D["r8_remove"] = [dict(block=b, kind=v[0]["kind"], loss500=sum(x["loss500"] for x in v) / len(v), benefit128=sum(x["benefit128"] for x in v) / len(v),
                           lo=min(x["benefit128"] for x in v), hi=max(x["benefit128"] for x in v), base=sum(r["names"][[n["d"] for n in r["names"]].index(128)]["benefit"] for r in rs) / len(rs)) for b, v in sorted(rm.items())]
    att = [x for r in rs for x in r["remove"] if x["kind"] == "a"]; mid = [x for r in rs for x in r["remove"] if x["kind"] != "a" and x["block"] in (2, 3, 5, 6, 7)]
    P["r8_att_nb_lo"] = rd(min(x["benefit128"] for x in att), 2); P["r8_att_nb_hi"] = rd(max(x["benefit128"] for x in att), 2)
    P["r8_att_l500_lo"] = rd(min(x["loss500"] for x in att)); P["r8_att_l500_hi"] = rd(max(x["loss500"] for x in att))
    P["r8_mid_nb_lo"] = rd(min(x["benefit128"] for x in mid), 2); P["r8_mid_nb_hi"] = rd(max(x["benefit128"] for x in mid), 2)
    P["r8_mid_l500_lo"] = rd(min(x["loss500"] for x in mid)); P["r8_mid_l500_hi"] = rd(max(x["loss500"] for x in mid))
    P["r8_base_l500_lo"] = rd(min(r["loss500"] for r in rs)); P["r8_base_l500_hi"] = rd(max(r["loss500"] for r in rs))
    b = [r["names"][[n["d"] for n in r["names"]].index(128)]["benefit"] for r in rs]; P["r8_base_nb_lo"] = rd(min(b), 2); P["r8_base_nb_hi"] = rd(max(b), 2)
    P["r8_base_nb"] = rd(sum(b) / len(b), 2); P["r8_att_nb"] = rd(sum(x["benefit128"] for x in att) / len(att), 2)
    P["r8_base_l500"] = rd(sum(r["loss500"] for r in rs) / len(rs)); P["r8_att_l500"] = rd(sum(x["loss500"] for x in att) / len(att))
    P["sum_row6"] = ("one-in-eight wren: removing its attention layer takes the name benefit from " + rd(sum(b) / len(b), 2) + " to "
                     + rd(sum(x["benefit128"] for x in att) / len(att), 2) + " nats (held-out loss " + rd(sum(x["loss500"] for x in att) / len(att)) + "); removing one fixed-size layer from block 3 on costs about the same loss ("
                     + rd(min(x["loss500"] for x in mid)) + " to " + rd(max(x["loss500"] for x in mid)) + ") and keeps it")
    rl = wren["r8last"]["probe"]
    a = [x["loss500"] for r in rl for x in r["remove"] if x["kind"] == "a"]; f = [x["loss500"] for r in rl for x in r["remove"] if x["kind"] != "a" and x["block"] >= 2]
    P["r8last_att_l500_lo"] = rd(min(a), 2); P["r8last_att_l500_hi"] = rd(max(a), 2); P["r8last_fix_l500_hi"] = rd(max(f), 2)
    P["r8mid_top_lo"] = pct(min(max(max(v["score"]) for v in r["name_heads"].values()) for r in rs))
if probe and "r8first" in wren and "probe" in wren["r8first"]:
    P["r8first_top_hi"] = pct(max(max(max(v["score"]) for v in r["name_heads"].values()) for r in wren["r8first"]["probe"]))
gp = load("granite_probe.json")
if gp:
    for r in gp.get("remove", []): r["kind"] = "attention" if r["kind"] in ("attention", "full_attention") else "mamba"
    for r in gp.get("remove", []): r["kind"] = "attention" if r["kind"] in ("attention", "full_attention") else "mamba"
    D["granite"] = {k: gp.get(k) for k in ("copy", "heads", "remove", "remove_base", "headoff", "story_loss", "attention_blocks", "memory", "params")}
    for c in gp.get("copy", []): P[f"grp_c{c['L']}"] = pct(c["acc"])
    if gp.get("remove_base"): P["gr_base_acc"] = pct(gp["remove_base"]["acc"]); P["gr_story"] = rd(gp["remove_base"]["story_loss"], 3)
    rmv = gp.get("remove", [])
    if rmv:
        att = [r for r in rmv if r["kind"] == "attention"]
        below = [r["block"] - 1 for r in att]                                   # the Mamba-2 block directly below each attention block
        for r in rmv: P[f"gr_rm{r['block'] + 1}_acc"] = pct(r["acc"]); P[f"gr_rm{r['block'] + 1}_sl"] = rd(r["story_loss"], 2)
        oth = [r for r in rmv if r["kind"] == "mamba" and r["block"] != 0 and r["block"] not in below]
        P["gr_oth_acc_lo"] = pct(min(r["acc"] for r in oth)); P["gr_oth_acc_hi"] = pct(max(r["acc"] for r in oth)); P["gr_n_oth"] = str(len(oth))
        P["gr_oth_sl_lo"] = rd(min(r["story_loss"] for r in oth), 2); P["gr_oth_sl_hi"] = rd(max(r["story_loss"] for r in oth), 2)
        P["gr_att_sl_lo"] = rd(min(r["story_loss"] for r in att), 2); P["gr_att_sl_hi"] = rd(max(r["story_loss"] for r in att), 2)
        P["gr_att_blocks"] = ", ".join(str(r["block"] + 1) for r in att)
    if gp.get("heads"):
        sc = sorted([(v, int(b), h) for b, d in gp["heads"].items() for h, v in enumerate(d["score"])], reverse=True)
        P["gr_n_heads"] = str(len(sc)); P["gr_top1"] = rd(sc[0][0] * 100, 1) + "%"; P["gr_top1_block"] = str(sc[0][1] + 1)
        P["gr_n_over50"] = str(sum(1 for v, _, _ in sc if v > 0.5)); P["gr_n_under5"] = str(sum(1 for v, _, _ in sc if v < 0.05))
        D["granite_heads_top"] = [[round(v, 3), b + 1, h] for v, b, h in sc[:12]]
    for k, v in (gp.get("headoff") or {}).items():
        ra = sorted(r["acc"] for r in v["random"]); rl = sorted(r["story_loss"] for r in v["random"])
        P[f"gr_off{k}_best"] = pct(v["best"]["acc"]); P[f"gr_off{k}_rlo"] = pct(ra[0]); P[f"gr_off{k}_rhi"] = pct(ra[-1])
        P[f"gr_off{k}_best_sl"] = rd(v["best"]["story_loss"], 2); P[f"gr_off{k}_rsl_lo"] = rd(rl[0], 2); P[f"gr_off{k}_rsl_hi"] = rd(rl[-1], 2)

if gp and gp.get("heads") and gp.get("headoff"):
    # the head the copy score misses: block 11 (0-based 10), head 4, copy score 0; every random set holding it lowers copying
    key = [10, 4]; P["gr_miss_score"] = pct(gp["heads"]["10"]["score"][4])
    for k, v in gp["headoff"].items():
        w = [r for r in v["random"] if key in r["heads"]]; wo = [r for r in v["random"] if key not in r["heads"]]
        P[f"gr_off{k}_with"] = ", ".join(pct(r["acc"]) for r in sorted(w, key=lambda r: -r["acc"])); P[f"gr_off{k}_wo_lo"] = pct(min(r["acc"] for r in wo))
        P[f"gr_off{k}_wo_sl_hi"] = rd(max(r["story_loss"] for r in wo), 2); P[f"gr_off{k}_n_with"] = str(len(w))
# round 3: ordinary-text cost of removing attention, per design (500-window subset, 3 seeds)
for nm in ("r8mid", "r8last", "r4"):
    if nm in wren and "probe" in wren[nm]:
        rs = wren[nm]["probe"]
        P[f"rmt_{nm}_base_lo"] = rd(min(r["loss500"] for r in rs)); P[f"rmt_{nm}_base_hi"] = rd(max(r["loss500"] for r in rs))
        fx = [x["loss500"] for r in rs for x in r["remove"] if x["kind"] != "a" and x["block"] >= 2]
        P[f"rmt_{nm}_fix_lo"] = rd(min(fx)); P[f"rmt_{nm}_fix_hi"] = rd(max(fx))
        for b in sorted({x["block"] for r in rs for x in r["remove"] if x["kind"] == "a"}):
            a = [x["loss500"] for r in rs for x in r["remove"] if x["kind"] == "a" and x["block"] == b]
            P[f"rmt_{nm}_att{b + 1}_lo"] = rd(min(a)); P[f"rmt_{nm}_att{b + 1}_hi"] = rd(max(a))
b1 = []; b2 = []
for nm in ("r8mid", "r8last", "r4"):
    for r in wren.get(nm, {}).get("probe", []):
        b1 += [x["loss500"] for x in r["remove"] if x["block"] == 0]; b2 += [x["loss500"] for x in r["remove"] if x["block"] == 1]
if b1:
    P["rm_b1_lo"] = rd(min(b1), 2); P["rm_b1_hi"] = rd(max(b1), 2); P["rm_b2_lo"] = rd(min(b2), 2); P["rm_b2_hi"] = rd(max(b2), 2)
if gp and gp.get("remove"):
    att_b = {i + 1 for i, t in enumerate(gp["types"]) if t == "attention"} if gp.get("types") else {11, 14, 18, 28}
    ma = sorted(r["story_loss"] for r in gp["remove"] if r["block"] + 1 not in att_b)
    import statistics
    P["gr_mamba_med"] = rd(statistics.median(ma), 3); P["gr_att_sl_hi3"] = rd(max(r["story_loss"] for r in gp["remove"] if r["block"] + 1 in att_b), 3)
    P["gr_n_mamba"] = str(len(ma)); P["gr_n_mamba_above_att"] = str(sum(1 for v in ma if v > max(r["story_loss"] for r in gp["remove"] if r["block"] + 1 in att_b)))
os.makedirs(os.path.join(H, "../parts"), exist_ok=True)
with open(os.path.join(H, "../parts/22_js_l10_data.js"), "w") as f:
    f.write("// written by src/lesson10/make_l10_data.py from src/lesson10/out/ and src/inputs/configs.json; do not edit by hand\n")
    f.write("window.L10D=" + json.dumps(D, separators=(",", ":")) + ";\n")
json.dump(P, open(os.path.join(O, "prose.json"), "w"), indent=0, sort_keys=True)
print("L10D keys", sorted(D), "prose keys", len(P))

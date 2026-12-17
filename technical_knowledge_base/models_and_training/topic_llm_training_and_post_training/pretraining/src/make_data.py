"""Lesson 7 page data. Reads runs/*.json (written by anneal.py, longctx.py, data_stats.py, memorize.py,
cloze_split.py, perstory.py, cloze_len.py, contam_probe.py) and writes parts/22_js_pt_0data.js (window.PTD, for the figures) and out/prose.json
(every @@KEY@@ in the parts). The sentences that read a result ("..._READ") assert the comparison they state,
so a rerun that changes the result stops the build instead of leaving a wrong sentence. CPU only, no network."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda f: json.load(open(os.path.join(HERE, "runs", f)))
an, pil, ds = R("anneal_robin.json"), R("anneal_wrenpilot.json"), R("data_stats.json")
lc, mem, cs = R("longctx.json"), R("memorize.json"), R("cloze_split.json")
ps = R("perstory.json"); ql = ps["quality_val_clean"]; PSG = ps["groups"]

pc = lambda x, d=1: f"{100 * x:.{d}f}%"
f3 = lambda x: f"{x:.3f}"
f2 = lambda x: f"{x:.2f}"
num = lambda n: f"{n:,}"
def mtok(n):
    return f"{n / 1e6:.1f} million"
def sgn(x, d=3):
    return ("+" if x >= 0 else "−") + f"{abs(x):.{d}f}"
def spts(x):  # percentage points
    return ("+" if x >= 0 else "\u2212") + f"{abs(x):.1f} points"
def dpts(a, b):  # a minus b in points, from the values as printed (one decimal of a per cent)
    return spts(round(round(100 * a, 1) - round(100 * b, 1), 1))

cfg = an["config"]
TPS = cfg["batch"] * 256
B = {k: v["eval"] for k, v in an["branches"].items()}
def br(k):
    e = B[k]
    return {"heldout_loss": e["heldout_loss"], "acc_sum": e["cloze"]["acc_sum"], "acc_mean": e["cloze"]["acc_mean"],
            "a3": e["words"]["heldout"]["all_three"], "a3_probe": e["words"]["probe"]["all_three"],
            "wu": e["words"]["heldout"]["word_use"]}
BR = {k: br(k) for k in B}
st, de, da, bo, ct = (BR[k] for k in ("stable", "decay", "data", "both", "contam"))
trunk = [{"step": e["step"], "tokens": e["tokens"], "loss": e["heldout_loss"], "acc_sum": e["cloze"]["acc_sum"],
          "acc_mean": e["cloze"]["acc_mean"], "a3": e["words"]["heldout"]["all_three"], "full": e.get("full", False)}
         for e in R("anneal_robintrunk.json")["trunk"]["evals"]]
# the trunk rerun (same seed and data order) measured every checkpoint on the full validation split; it must match the first run
_t1 = {e["step"]: e for e in an["trunk"]["evals"]}
for t in trunk:
    assert abs(t["acc_sum"] - _t1[t["step"]]["cloze"]["acc_sum"]) < 0.011, t["step"]
assert abs(trunk[-1]["loss"] - _t1[cfg["trunk_steps"]]["heldout_loss"]) < 0.003
quick = [t for t in trunk if t["step"] < cfg["trunk_steps"]]   # the mid-trunk checkpoints
pool = an["pool"]

P = {}
P["TRUNK_STEPS"] = num(cfg["trunk_steps"]); P["BR_STEPS"] = num(cfg["branch_steps"])
P["TRUNK_TOK"] = mtok(cfg["trunk_steps"] * TPS); P["BR_TOK"] = mtok(cfg["branch_steps"] * TPS)
P["BR_SHARE"] = pc(cfg["branch_steps"] / (cfg["trunk_steps"] + cfg["branch_steps"]), 0)
P["Q_N"] = str(pool["words_windows_per_batch"]); P["Q_PCT"] = pc(pool["words_windows_per_batch"] / cfg["batch"], 0)
P["POOL_EX"] = num(pool["examples_clean"]); P["POOL_TOK"] = mtok(pool["tokens_clean"]); P["POOL_EPOCHS"] = f"{pool['epochs_of_pool_per_branch']:.0f}"
P["PEAK_LR"] = f"{cfg['peak_lr']:.1e}".replace("e-03", " × 10<sup>−3</sup>")
P["FIG0_TOK"] = f"{(cfg['trunk_steps'] + cfg['branch_steps']) * TPS / 1e6:.0f} million"
assert (cfg["trunk_steps"] + cfg["branch_steps"]) * TPS < 485_801_984
P["FIG0_LOSS"] = f"{f3(de['heldout_loss'])} and {f3(bo['heldout_loss'])}"
P["FIG0_A3_DECAY"] = pc(de["a3"]); P["FIG0_A3_BOTH"] = pc(bo["a3"])
assert abs(de["heldout_loss"] - bo["heldout_loss"]) < 0.03 and bo["a3"] > 5 * max(de["a3"], 0.01)
r3 = lambda x: round(x, 3)
r1p = lambda x: round(100 * x, 1)
for k, x in (("ST", st), ("DE", de), ("DA", da), ("BO", bo)):
    P[k + "_LOSS"] = f3(x["heldout_loss"]); P[k + "_A3"] = pc(x["a3"]); P[k + "_CLZ"] = pc(x["acc_mean"])
# differences from the printed (rounded) values, so the reader's subtraction agrees
rl = r3(r3(de["heldout_loss"]) - r3(st["heldout_loss"])); dl = r3(r3(bo["heldout_loss"]) - r3(de["heldout_loss"]))
ra = round(r1p(de["a3"]) - r1p(st["a3"]), 1); dda = round(r1p(bo["a3"]) - r1p(de["a3"]), 1); dsa = round(r1p(da["a3"]) - r1p(st["a3"]), 1)
P["RATE_LOSS"] = sgn(rl); P["DATA_LOSS"] = sgn(dl)
P["RATE_A3"] = ("+" if ra >= 0 else "\u2212") + f"{abs(ra):.1f} points"; P["DATA_A3"] = ("+" if dda >= 0 else "\u2212") + f"{abs(dda):.1f} points"
P["DATA_ALONE_A3"] = ("+" if dsa >= 0 else "\u2212") + f"{abs(dsa):.1f} points"
assert rl < 0 and abs(rl) > 3 * abs(dl) and dda > 5 * abs(ra) and dda > dsa + 5
assert da["a3"] > 0.5 * bo["a3"] and da["heldout_loss"] > de["heldout_loss"]
pb_ = {k: v["eval"]["words"]["heldout"]["all_three"] for k, v in pil["branches"].items()}
assert pb_["both"] - pb_["decay"] > pb_["data"] - pb_["stable"]
pr = lambda x: round(100 * x, 1)
inter_ = round((pr(bo["a3"]) - pr(de["a3"])) - (pr(da["a3"]) - pr(st["a3"])), 1)
_v = lambda n: sum(x * (1 - x) for x in (st["a3"], de["a3"], da["a3"], bo["a3"])) / n
se_i200, se_i800 = 100 * _v(200) ** 0.5, 100 * _v(800) ** 0.5
pil_i = round((pr(pb_["both"]) - pr(pb_["decay"])) - (pr(pb_["data"]) - pr(pb_["stable"])), 1)
assert inter_ > 1.5 * se_i200 and pil_i > 0
dl_new = r3(r3(bo["heldout_loss"]) - r3(da["heldout_loss"]))
dec_new = round(r1p(bo["a3"]) - r1p(da["a3"]), 1)
assert abs(dl_new - rl) < 0.02 and dec_new > 5 * abs(ra)
dec_s = ("+" if dec_new >= 0 else "\u2212") + f"{abs(dec_new):.1f}"
P["AN_READ"] = (f"Read the Words score along each row and down each column. The new data adds {P['DATA_ALONE_A3']} with η held and {P['DATA_A3']} with η decayed; "
                f"the decay adds {P['RATE_A3']} with plain data and {dec_s} points with the new data. "
                f"So the levers interact, likely but not certainly, and a \"rate part\" and a \"data part\" depend on the order you take them in: from stable, the decay looks worthless for the task; from the data branch, it is worth "
                f"{abs(dec_new):.1f} points. Held-out loss and the story-ending test barely interact: the decay lowers the loss by {abs(rl):.3f} with plain data and {abs(dl_new):.3f} with the new data, "
                f"and the new data costs {sgn(dl)} on top of the decay, since a slice of every batch was no longer plain stories.")
P["AN_SURE"] = (f"The differences are taken from the printed figures. The {inter_:.1f}-point gap between the two routes is the interaction: about {inter_ / se_i200:.1f} standard errors with the 200 prompts as the independent unit, "
                f"{inter_ / se_i800:.1f} counting all 800 stories. Each branch is one run from one seed. A smaller pilot of the same four branches on wren points the same way ({pil_i:+.1f} points). "
                f"Why the data teaches more while the rate falls is not tested here.")
P["BO_HELD"] = pc(bo["a3"]); P["BO_PROBE"] = pc(bo["a3_probe"]); P["CT_HELD"] = pc(ct["a3"]); P["CT_PROBE"] = pc(ct["a3_probe"])
gap_ct, gap_bo = ct["a3"] - ct["a3_probe"], bo["a3"] - bo["a3_probe"]
G_CT, G_BO = dpts(ct["a3"], ct["a3_probe"]), dpts(bo["a3"], bo["a3_probe"])
se_diff = (2 * bo["a3"] * (1 - bo["a3"]) / 800) ** 0.5
assert abs(gap_ct) < se_diff and abs(gap_bo) < 1.5 * se_diff
dd_ = round(round(round(100 * ct["a3"], 1) - round(100 * ct["a3_probe"], 1), 1) - round(round(100 * bo["a3"], 1) - round(100 * bo["a3_probe"], 1), 1), 1)
se_dd = 100 * se_diff * 2 ** 0.5
se_dd200 = 100 * (sum(x * (1 - x) for x in (ct["a3"], ct["a3_probe"], bo["a3"], bo["a3_probe"])) / 200) ** 0.5
assert abs(dd_) < 2 * se_dd
P["CT_READ"] = (f"The gain from planting is the contam branch's test-minus-probe difference ({G_CT}) less the both branch's ({G_BO}): "
                f"{'+' if dd_ >= 0 else chr(0x2212)}{abs(dd_):.1f} points, inside the noise. Planting the test bought nothing measurable on this score.")
cp = R("contam_probe.json")["models"]
cc, cb = cp["l7-robin-contam"], cp["l7-robin-both"]
P["CP_CT_HELD"] = f3(cc["heldout"]["story_loss"]); P["CP_CT_PROBE"] = f3(cc["probe"]["story_loss"])
P["CP_BO_HELD"] = f3(cb["heldout"]["story_loss"]); P["CP_BO_PROBE"] = f3(cb["probe"]["story_loss"])
assert cc["heldout"]["story_loss"] < cc["probe"]["story_loss"] - 0.1 and abs(cb["heldout"]["story_loss"] - cb["probe"]["story_loss"]) < 0.1
assert cc["heldout"]["exact_32"] == 0
P["CP_READ"] = (f"Contam's loss on the planted reference stories fell well below its loss on the probe ones, yet given only the prompt and picking the likeliest token each time it never wrote the first 32 tokens "
                f"of one exactly (on average the first {cc['heldout']['mean_matching_tokens']:.0f} matched, against {cc['probe']['mean_matching_tokens']:.0f} on probe stories it never read: "
                f"mostly stock openings like \"Once upon a time, there was a little ...\"). "
                f"Whether contamination inflates a score depends on what the score rewards. This one checks only that three words appear, a skill the branch "
                f"already had from {num(pool['examples_clean'])} other examples, so partly memorising 200 particular stories added nothing. Scores that reward one "
                f"specific answer (a multiple-choice letter, a number, an exact ending) are where memorised items pay, which is why Llama 3 measured the gain "
                f"benchmark by benchmark.")

# trunk and evaluation
q0, q1 = quick[0], quick[-1]
P["EV_S0"] = num(q0["step"]); P["EV_S1"] = num(q1["step"]); P["EV_L0"] = f3(q0["loss"]); P["EV_L1"] = f3(q1["loss"])
P["EV_C0"] = pc(q0["acc_sum"]); P["EV_C1"] = pc(q1["acc_sum"]); P["EV_M0"] = pc(q0["acc_mean"]); P["EV_M1"] = pc(q1["acc_mean"])
assert max(t["a3"] for t in trunk) < 0.02
P["EV_SE"] = f"{100 * (q1['acc_mean'] * (1 - q1['acc_mean']) / 1000) ** 0.5:.1f}"
assert abs(q1["acc_mean"] - st["acc_mean"]) < 0.02
P["EV_W1"] = "under 1%" if max(t["a3"] for t in trunk) < 0.01 else "under 2%"
rb = cs["models"]["robin-base"]
P["RB_CLZ"] = pc(rb["sum"]["all"]); P["RB_CLZM"] = pc(rb["mean"]["all"])
P["EV_NORM_GAP"] = f"{100 * (rb['mean']['all'] - rb['sum']['all']):.0f}"
assert rb["mean"]["all"] > rb["sum"]["all"]

# data statistics
tr, ed = ds["train"], ds["exact_duplicates"]
P["TS_STORIES"] = num(tr["stories"]); P["TS_TOKENS"] = num(tr["tokens"]); P["TS_MEAN"] = f"{tr['mean_tokens']:.0f}"
P["TS_MEDIAN"] = num(tr["median_tokens"]); P["TS_P99"] = num(tr["p99_tokens"]); P["TS_MAX"] = num(tr["max_tokens"]); P["TS_OVER256"] = pc(tr["share_over_256"])
P["DUP_COPIES"] = num(ed["copies_of_earlier"]); P["DUP_SHARE"] = pc(ed["share_of_stories"]); P["DUP_TOK"] = mtok(ed["tokens_in_copies"])
P["DUP_TOKSHARE"] = pc(ed["share_of_tokens"])
h = ed["copies_histogram_capped10"]
P["DUP_PAIRS"] = num(h["2"]); P["DUP_TRIPLES"] = num(h.get("3", 0))
assert h["2"] + 2 * h.get("3", 0) == ed["copies_of_earlier"]
vit = ds["val_in_train_exact"]
P["VIT_N"] = num(vit["stories"]); P["VIT_SHARE"] = pc(vit["share"], 0)
ng = {g["n"]: g for g in ds["ngram_overlap"]}
P["NG13_ANY"] = pc(ng[13]["stories_with_any"], 0); P["NG50_ANY"] = pc(ng[50]["stories_with_any"], 0)
assert ng[13]["stories_with_any"] > 2.5 * vit["share"] and abs(ng[50]["stories_with_any"] - vit["share"]) < 0.02

# memorisation and the held-out split
g = mem["groups"]
P["MEM_PRE_TWICE"] = f"{g['twice']['mean_matching_tokens']:.1f}"; P["MEM_PRE_CLEAN"] = f"{g['val_clean']['mean_matching_tokens']:.1f}"
assert all(g[k]["exact_64"] == 0 for k in g)
# robin-base story by story (perstory.py): the one measure behind sections 2 and 7
pv = {k: PSG[k]["loss"] for k in PSG}
for k, key in (("val_clean", "VCLEAN"), ("val_in_train", "VIN"), ("once", "ONCE"), ("twice", "TWICE"), ("val_all", "VALL")):
    P["PS_" + key] = f3(pv[k])
P["PS_VIN_N"] = num(PSG["val_in_train"]["stories"]); P["PS_VCLEAN_N"] = num(PSG["val_clean"]["stories"])
P["PS_SE_TR"] = f"{max(PSG['once']['se'], PSG['twice']['se']):.3f}"; P["PS_SE_V"] = f"{PSG['val_in_train']['se']:.3f} and {PSG['val_clean']['se']:.3f}"
r3_ = lambda x: round(x, 3)
d_read = r3_(r3_(pv["val_clean"]) - r3_(pv["val_in_train"])); d_tr = r3_(r3_(pv["val_clean"]) - r3_(pv["once"])); d_2 = r3_(r3_(pv["twice"]) - r3_(pv["once"]))
se_rd = (PSG["val_clean"]["se"] ** 2 + PSG["val_in_train"]["se"] ** 2) ** 0.5; se_tr = (PSG["val_clean"]["se"] ** 2 + PSG["once"]["se"] ** 2) ** 0.5; se_2 = (PSG["once"]["se"] ** 2 + PSG["twice"]["se"] ** 2) ** 0.5
assert d_read > 5 * se_rd and abs(d_read - d_tr) < 0.02 and d_2 > -2 * se_2
P["PS_READ"] = (f"Reading a story once lowered its loss by about {d_read:.3f} nats per token against the never-read stories' {P['PS_VCLEAN']}, " + ("the same" if abs(d_read - d_tr) < 0.003 else "about the same") +
                f" whether the story sits in the validation split or the training split. Reading it twice bought nothing more: the stories read twice score " + ("higher" if d_2 > 0 else "no lower") +
                f" than those read once ({d_2:+.3f}). They may simply be a different kind of story, if the copies are a block of the dataset included twice. "
                f"So one pass leaves a small loss gain on a story read, and no recitation of it (the aside): a model of robin's size has learned the stories' patterns far more than the stories.")
P["PS_GAP"] = f"{d_read:.3f}"
P["PS_SE_VIN"] = f"{PSG['val_in_train']['se']:.3f}"; P["PS_SE_VCL"] = f"{PSG['val_clean']['se']:.3f}"; P["PS_SE_D1"] = f"{se_rd:.3f}"; P["PS_SE_D2"] = f"{se_tr:.3f}"
P["HS_IN"] = P["PS_VIN"]; P["HS_CLEAN"] = P["PS_VCLEAN"]; P["HS_ALL"] = P["PS_VALL"]
hs = mem["heldout_split"]
P["HSW_IN"] = f3(hs["val_also_in_train"]); P["HSW_CLEAN"] = f3(hs["val_clean"]); P["HSW_ALL"] = f3(hs["all"])
assert hs["val_clean"] > hs["val_also_in_train"]
P["HS_GAP"] = f"{r3_(r3_(pv['val_clean']) - r3_(pv['val_all'])):.3f}"
P["HS_READ"] = (f"Over the whole split the copies make the held-out loss look {P['HS_GAP']} nats better than robin-base's loss on clean stories (about {P['PS_GAP']} on each copied story): "
                f"small, because robin read each copy once, but the course's held-out number is not quite held out.")
P["CS_N"] = num(cs["items_story_in_train"]); P["CS_IN"] = pc(rb["mean"]["in_train"]); P["CS_CLEAN"] = pc(rb["mean"]["clean"])
dc = rb["mean"]["in_train"] - rb["mean"]["clean"]
n_in = cs["items_story_in_train"]; n_cl = cs["items"] - n_in
p_ = rb["mean"]["all"]; se_cs = (p_ * (1 - p_) * (1 / n_in + 1 / n_cl)) ** 0.5
assert abs(dc) < 2 * se_cs
P["CS_READ"] = (f"A difference of {dpts(rb['mean']['in_train'], rb['mean']['clean'])}, inside the noise (the aside below): "
                f"no measurable gain from having trained on the stories. One pass over a story does not hand a 27M model its ending.")
P["CT_SURE"] = (f"Counting the 800 stories as independent, the standard error of that {'+' if dd_ >= 0 else chr(0x2212)}{abs(dd_):.1f} is about {se_dd:.1f} points; counting the 200 prompts, as section 4 does, about {se_dd200:.1f}. "
                f"The story-ending split's {dpts(rb['mean']['in_train'], rb['mean']['clean'])} has a standard error of about {100 * se_cs:.1f} points ({num(n_in)} and {num(n_cl)} items). One seed per branch.")

# the story-ending test: is the true ending longer? (cloze_len.py)
cl = R("cloze_len.json")
tl_, ts_ = cl["true_longest"], cl["true_shortest"]
assert ts_["acc_sum"] - tl_["acc_sum"] > 0.2 and abs(cl["mean_true_tokens"] - cl["mean_option_tokens"]) < 1.5
P["CL_READ"] = (f"The wrong endings are other stories' true endings, so on average they are as long as the right one ({cl['mean_true_tokens']:.1f} tokens against {cl['mean_option_tokens']:.1f}); "
                f"what matters is the item, and summed scoring is strongly biased by length. Where the true ending is the shortest of the four ({num(ts_['items'])} items), summed scoring gets {pc(ts_['acc_sum'])}; where it is the longest "
                f"({num(tl_['items'])} items), {pc(tl_['acc_sum'])}. On the other {num(cl['neither']['items'])} items it gets {pc(cl['neither']['acc_sum'])}. Per-token scoring gets {pc(ts_['acc_mean'])}, {pc(tl_['acc_mean'])} and {pc(cl['neither']['acc_mean'])}.")

# long context
L = lc["runs"]
def bk(name, b):
    return f3(L[name]["by_position"]["buckets"][b])
P["LC_SHORT_TOK"] = mtok(lc["config"]["short_steps"] * 16384) if "short_steps" in lc["config"] else mtok(4000 * 16384)
P["LC_SHORT_B1"] = bk("short", "1-128"); P["LC_SHORT_B4"] = bk("short", "385-512")
P["LC_SHORT_C1"] = f2(L["short"]["copy"]["first_copy"]); P["LC_SHORT_C2"] = f2(L["short"]["copy"]["second_copy"])
P["LC_PI_B1"] = bk("pi", "1-128"); P["LC_PI_B4"] = bk("pi", "385-512"); P["LC_PI_C2"] = f2(L["pi"]["copy"]["second_copy"])
P["LC_E10_B4"] = bk("ext-10k", "385-512"); P["LC_E10_C2"] = f2(L["ext-10k"]["copy"]["second_copy"])
P["LC_E100_B4"] = bk("ext-100k", "385-512"); P["LC_E100_C2"] = f2(L["ext-100k"]["copy"]["second_copy"])
P["LC_REF_B4"] = bk("ref-512", "385-512"); P["LC_REF_C2"] = f2(L["ref-512"]["copy"]["second_copy"])
ext_tok = L["ext-10k"]["ext_tokens"]
P["LC_EXT_STEPS"] = num(ext_tok // 16384); P["LC_EXT_TOK"] = mtok(ext_tok)
P["LC_EXT_SHARE"] = pc(ext_tok / (4000 * 16384), 1)
P["LC_REF_C1"] = f2(L["ref-512"]["copy"]["first_copy"])
P["LC_E10_C1"] = f2(L["ext-10k"]["copy"]["first_copy"]); P["LC_E100_C1"] = f2(L["ext-100k"]["copy"]["first_copy"])
P["LC_PI_C1"] = f2(L["pi"]["copy"]["first_copy"]); P["LC_REF_B1"] = bk("ref-512", "1-128")
P["LC_E10_B1"] = bk("ext-10k", "1-128"); P["LC_E100_B1"] = bk("ext-100k", "1-128")
b = lambda n, k: L[n]["by_position"]["buckets"][k]
cpy = lambda n: L[n]["copy"]
assert b("short", "385-512") > 2 * b("short", "1-128") and cpy("short")["second_copy"] > cpy("short")["first_copy"] + 0.5
assert b("pi", "1-128") > b("short", "1-128") + 0.3 and max(b("pi", k) for k in ("1-128", "129-256", "257-384", "385-512")) - min(b("pi", k) for k in ("1-128", "129-256", "257-384", "385-512")) < 0.1
assert b("ext-100k", "385-512") < b("ext-10k", "385-512") < b("pi", "385-512") and b("ref-512", "385-512") < b("ext-100k", "385-512")
assert all(cpy(n)["first_copy"] - cpy(n)["second_copy"] < 0.15 for n in ("ext-10k", "ext-100k", "ref-512"))
P["LC_SHORT_S1"] = f2(L["short"]["copy_short"]["first_copy"]); P["LC_SHORT_S2"] = f2(L["short"]["copy_short"]["second_copy"])
P["LC_PI_S1"] = f2(L["pi"]["copy_short"]["first_copy"]); P["LC_PI_S2"] = f2(L["pi"]["copy_short"]["second_copy"])
P["LC_E10_S1"] = f2(L["ext-10k"]["copy_short"]["first_copy"]); P["LC_E10_S2"] = f2(L["ext-10k"]["copy_short"]["second_copy"])
P["LC_E100_S1"] = f2(L["ext-100k"]["copy_short"]["first_copy"]); P["LC_E100_S2"] = f2(L["ext-100k"]["copy_short"]["second_copy"])
P["LC_REF_S1"] = f2(L["ref-512"]["copy_short"]["first_copy"]); P["LC_REF_S2"] = f2(L["ref-512"]["copy_short"]["second_copy"])
pp = L["short"]["by_position"]["per_position"]   # index 0 is position 1
P["LC_FLAT_LO"] = f2(min(pp[99:160])); P["LC_FLAT_HI"] = f2(max(pp[99:160])); P["LC_P176"] = f2(pp[175]); P["LC_P256"] = f2(pp[255])
assert max(pp[99:160]) - min(pp[99:160]) < 0.15 and pp[175] > max(pp[99:160]) and pp[255] > 1.5 * max(pp[99:160])
gain = lambda n, t: L[n][t]["first_copy"] - L[n][t]["second_copy"]
pg = lambda n, t: round(round(L[n][t]["first_copy"], 2) - round(L[n][t]["second_copy"], 2), 2)   # from the printed rows
names = {"SHORT": "short", "PI": "pi", "E10": "ext-10k", "E100": "ext-100k", "REF": "ref-512"}
LATE = ("pi", "ext-10k", "ext-100k", "ref-512")
assert all(gain(n, "copy_short") > 0.12 for n in names.values()) and all(gain(n, "copy") < 0.1 for n in LATE) and gain("short", "copy") < -0.5
assert all(gain(n, "copy_short") > 1.5 * gain(n, "copy") for n in LATE)
P["LC_READ"] = ("Read the rows top to bottom. Without the stage, the loss climbs past position 128 and the second copy of a story is even harder than the first: "
                "at positions it never trained on, wren's attention is scrambled. Dividing positions by 4 keeps every angle inside the trained range, so the loss is flat across the window, "
                "but worse at the start, where nearby tokens now look closer together than in training. A stage of a few hundred steps at 512 brings the end of the window close to the reference, "
                "a little closer with the base raised first, and leaves positions 1 to 128 where they were. "
                f"The copy test says what the window is used for. 51 positions back, every wren finds the second copy easier, by {min(pg(n, 'copy_short') for n in names.values()):.2f} to {max(pg(n, 'copy_short') for n in names.values()):.2f} nats: "
                "it does use text 51 back, a little, far from copying (a copier would score near zero), and reusing the story's names and words explains that as well as matching does. "
                f"201 positions back, in every row but the first the second copy is only {min(pg(n, 'copy') for n in LATE):.2f} to {max(pg(n, 'copy') for n in LATE):.2f} nats easier, even for the wren trained at 512 throughout. "
                "So these runs taught wren to predict well anywhere in a long window, not to use text from far back: TinyStories rarely repeats a passage 200 tokens later, so nothing rewarded it. "
                "A model uses a long window only for what its data asks of it, which is why long-context stages upsample long documents and check retrieval tasks.")
assert all(abs(b(n, "1-128") - b("short", "1-128")) < 0.03 for n in ("ext-10k", "ext-100k"))

# quality
q = ql["percentiles"]
for k in ("1", "10", "50", "90", "99"):
    P["QUAL_P" + k] = f2(q[k])
P["QUAL_TOP_NA"] = pc(ql["top1pct"]["non_ascii_share"], 0); P["QUAL_ALL_NA"] = pc(ql["all"]["non_ascii_share"], 1)
P["QUAL_N"] = num(ql["stories"]); P["QUAL_P999"] = f2(ql["percentiles"]["99.9"])
P["QUAL_HI4"] = ql["highest"][3]["start"].replace('"', "\u201d") + " ..."
P["QUAL_LO1"] = ql["lowest"][0]["start"].replace("\u2014", ", ").replace("<", "&lt;").replace(">", "&gt;").replace('"', "\u201d") + " ..."
P["QUAL_HI1"] = ql["highest"][0]["start"].replace("\u2014", ", ").replace("<", "&lt;").replace(">", "&gt;").replace('"', "\u201d") + " ..."

# the wren pilot (Advanced A8)
pb = {k: v["eval"] for k, v in pil["branches"].items()}
P["PI_ST_LOSS"] = f3(pb["stable"]["heldout_loss"]); P["PI_DE_LOSS"] = f3(pb["decay"]["heldout_loss"])
P["PI_DE_A3"] = pc(pb["decay"]["words"]["heldout"]["all_three"]); P["PI_DA_A3"] = pc(pb["data"]["words"]["heldout"]["all_three"])
P["PI_BO_LOSS"] = f3(pb["both"]["heldout_loss"]); P["PI_BO_A3"] = pc(pb["both"]["words"]["heldout"]["all_three"])
P["PI_CT_A3"] = pc(pb["contam"]["words"]["heldout"]["all_three"])

for k, v in P.items():
    assert "\u2014" not in v, k

D = {"anneal": {"config": {"peak_lr": cfg["peak_lr"], "warmup": cfg["warmup"], "trunk_steps": cfg["trunk_steps"],
                           "branch_steps": cfg["branch_steps"], "batch": cfg["batch"]},
                "q_pct": P["Q_PCT"], "branches": BR},
     "trunk": [t for t in trunk if t["step"] < cfg["trunk_steps"]],
     "dup": {"once": h["1"], "twice": h["2"], "thrice": h.get("3", 0)},
     "mem": {"groups": g}, "perstory": PSG, "cloze_split": cs,
     "longctx": {k: {"per_position": v["by_position"]["per_position"], "copy": v["copy"]} for k, v in L.items()},
     "quality": {"percentiles": q}, "contam_probe": {"contam": cc, "both": cb}}
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(P, open(os.path.join(HERE, "out", "prose.json"), "w"), indent=1, ensure_ascii=False)
open(os.path.join(HERE, "parts", "22_js_pt_0data.js"), "w").write(
    "// Written by src/make_data.py from src/runs/*.json; do not edit.\nwindow.PTD=" + json.dumps(D, separators=(",", ":")) + ";\n")
print("make_data:", len(P), "keys")

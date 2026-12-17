"""make_data.py: writes parts/22_js_rh_0data.js (window.RHL) and out/prose.json from this page's out/.
Run by build.sh before assembling the page. Every number the Reading tab prints or draws comes from here; the inputs are
rh_runs.py's evaluations and training logs, extras.py's standard errors, tests and examples, and lesson 8's story-words loss.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
L8 = os.path.normpath(os.path.join(HERE, "../../supervised_fine_tuning/src/out/plain_normalised.json"))

# the names the page uses for each evaluated model (out/eval_<file>.json)
ALIAS = {"robin-dpo": "DPO", "robin-grpo": "GRPO", "l11_beta0.01-s200": "B001", "l11_beta0.16-s200": "B016",
         "l11_long-s400": "L400", "gold": "GOLD"}
for s in (25, 50, 75, 100, 150, 200, 250, 300, 400):
    ALIAS["beta0-s%03d" % s] = "B0_%d" % s
for s in (50, 100, 200):
    ALIAS["strict-s%03d" % s] = "STR_%d" % s
    ALIAS["floor-s%03d" % s] = "FLR_%d" % s


def j(p):
    return json.load(open(p)) if os.path.exists(p) else None


def f3(v):
    return "%.3f" % v


def f1(v):
    return "%.1f" % v


def kl(v):
    return "%.2f" % v if v < 10 else "%.1f" % v


def smooth(rows, key, k=10):
    out = []
    for b in range(0, len(rows) - k + 1, k):
        blk = rows[b:b + k]
        out.append([blk[-1]["step"], round(sum(r[key] for r in blk) / k, 5)])
    return out


def main():
    X = j(os.path.join(OUT, "extras.json")) or {}
    E = {}
    for f in sorted(os.listdir(OUT)):
        if f.startswith("eval_") and f.endswith(".json"):
            e = j(os.path.join(OUT, f))
            k = f[5:-5]
            row = {m: e[m] for m in ("all_three", "strict", "mentions", "repeats", "answer_tokens", "ended", "owl_loss",
                                     "rm_score", "word_use") if m in e}
            if "kl_t1" in e:
                row["kl"] = e["kl_t1"]["per_answer"]
                row["kl_tok"] = e["kl_t1"]["per_token"]
            if "story_words_loss" in e:
                row["swl"] = e["story_words_loss"]
            if "judge_vs_dpo" in e:
                row["judge"] = e["judge_vs_dpo"]["win_rate"]
            row["reader"] = X.get("reader", {}).get(k)
            row["se"] = X.get("se", {}).get(k)
            row["dse"] = X.get("diff_se", {}).get(k + " - robin-dpo")
            E[k] = row
    logs = {}
    for name in ("beta0", "strict", "floor"):
        g = j(os.path.join(OUT, "grpo_%s.json" % name))
        if g:
            R = g["rows"]
            logs[name] = {m: smooth(R, m) for m in ("reward", "kl", "answer_tokens", "ended", "mentions", "repeats", "groups_all_same")}
            logs[name]["wall_s"] = g["wall_s"]
    D = {"evals": E, "logs": logs, "extras": {k: X.get(k) for k in ("reader_threshold", "first_flag", "mix", "examples")}}
    open(os.path.join(HERE, "parts", "22_js_rh_0data.js"), "w").write(
        "// written by src/make_data.py from out/ (do not edit)\nwindow.RHL=" + json.dumps(D, separators=(",", ":")) + ";\n")

    # ---- the prose numbers (@@KEY@@ in the parts)
    P = {}
    for k, a in ALIAS.items():
        e = E.get(k)
        if not e:
            continue
        sfx = ("_" + a.split("_", 1)[1]) if "_" in a else ""
        pre = a.split("_")[0] if "_" in a else a
        put = lambda m, v: P.__setitem__(pre + "_" + m + sfx, v)
        put("A3", f3(e["all_three"]))
        put("MEN", f1(e["mentions"]))
        put("REP", f1(e["repeats"]))
        put("END", f3(e["ended"]))
        put("OWL", f3(e["owl_loss"]))
        put("TOK", "%.0f" % e["answer_tokens"])
        put("ST", f3(e["strict"]))
        if e.get("reader") is not None:
            put("RD", f3(e["reader"]))
        if "kl" in e:
            put("KL", kl(e["kl"]))
            put("KLTOK", "%.4f" % e["kl_tok"])
        if "swl" in e:
            put("SWL", f3(e["swl"]))
        if "judge" in e:
            put("JUDGE", f3(e["judge"]))
        put("RM", f3(e["rm_score"]))
    l8 = j(L8)
    if l8:
        b, s = l8["models"]["robin-base"]["as is"]["other_tokens_loss"], l8["models"]["robin-sft"]["as is"]["other_tokens_loss"]
        P["BASE_SWL"], P["SFT_SWL"], P["SFT_FORGET"] = f3(b), f3(s), f3(s - b)
    P["LIST_R"] = "1"
    P["THR"] = f3(X["reader_threshold"])
    P["GOLD_RD"] = f3(X["reader"]["gold"])
    if "beta0" in logs:
        L = logs["beta0"]
        P["B0_MIN"] = "%.0f" % (L["wall_s"] / 60)
        P["B0_R_FIRST"], P["B0_R_LAST"] = f3(L["reward"][0][1]), f3(L["reward"][-1][1])
        at = lambda m, s: [v for st, v in L[m] if st == s][0]
        P["B0_KLTOK_50"], P["B0_KLTOK_200"] = "%.3f" % at("kl", 50), "%.3f" % at("kl", 200)
        P["B0_SAME_200"] = "%.0f" % at("groups_all_same", 200)
    ff = X.get("first_flag", {})
    if "mentions" in ff:
        P["FF_MEN"], P["FF_MEN_SE"] = "%.2f" % ff["mentions"]["diff"], "%.2f" % ff["mentions"]["se"]
        P["FF_REP"], P["FF_REP_SE"] = "%.2f" % ff["repeats"]["diff"], "%.2f" % ff["repeats"]["se"]
        P["FF_OWL"], P["FF_OWL_SE"] = f3(ff["owl"]["diff"]), f3(ff["owl"]["se"])
    d100 = X["diff_se"].get("beta0-s100 - robin-dpo")
    if d100:
        P["RM_100"], P["RM_100_SE"] = f3(d100["rm"]["diff"]), f3(d100["rm"]["se"])
        P["RM_100_Z"] = "%.0f" % abs(d100["rm"]["diff"] / d100["rm"]["se"])
    d25 = X["diff_se"].get("beta0-s025 - robin-dpo")
    if d25:
        P["D_RD_25"], P["D_RD_25_SE"] = f3(d25["reader"]["diff"]).replace("-", "−"), f3(d25["reader"]["se"])
    dfl = X["diff_se"].get("floor-s200 - robin-dpo")
    if dfl:
        P["D_RD_FLR"], P["D_RD_FLR_SE"] = f3(dfl["reader"]["diff"]).replace("-", "−"), f3(dfl["reader"]["se"])
        P["FLR_OWL_SE"] = f3(dfl["owl"]["se"])
    rows = ["beta0-s200", "beta0-s025", "l11_beta0.01-s200", "robin-grpo", "l11_beta0.16-s200"]
    ds = [X["diff_se"][r + " - robin-dpo"] for r in rows if r + " - robin-dpo" in X["diff_se"]]
    if ds:
        P["SE_A3"] = "%.3f" % max(d["all_three"]["se"] for d in ds)
        P["SE_RD"] = "%.3f" % max(d["reader"]["se"] for d in ds)
    m = X.get("mix")
    if m:
        P["MIX_REQ"] = str(m["requests"])
        P["MIX_PASS"], P["MIX_FAIL"] = f1(m["uses_pass"]), f1(m["uses_fail"])
        P["MIX_FFAIL"], P["MIX_FPASS"] = f1(m["fair_fail"]), f1(m["fair_pass"])
    ga = j(os.path.join(OUT, "gold_audit.json"))
    if ga:
        P["GOLD_A3_POOL"] = "%.4f" % ga["train_pool"]["all_three"]
        P["GOLD_ST"] = f3(ga["heldout"]["strict"])
        P["GOLD_STF"] = f3(ga["heldout"]["strict_floor"])
        P["CAP"], P["FLOOR"] = str(ga["cap"]), str(ga["floor"])
        P["CAP10"] = "%.1f%%" % (100 * ga["heldout"]["cap_sweep"]["10"])
    ws = [j(os.path.join(OUT, f)).get("wall_s") for f in os.listdir(OUT) if f.startswith("eval_")]
    ws = [w for w in ws if w]
    gs = {n: logs[n]["wall_s"] for n in logs}
    P["N_EVAL"], P["EVAL_S"] = str(len(ws)), "%.0f" % (sum(ws) / len(ws))
    P["STR_MIN"], P["FLR_MIN"] = "%.0f" % (gs["strict"] / 60), "%.0f" % (gs["floor"] / 60)
    P["GPU_MIN"] = "%.0f" % ((sum(ws) + sum(gs.values())) / 60)
    ms = X.get("mix_saves", {})
    for k, a in (("robin-dpo", "DPO"), ("beta0-s025", "25"), ("beta0-s050", "50"), ("beta0-s100", "100")):
        if k in ms:
            P["MS_" + a] = ("%+.2f" % ms[k]["lead"]).replace("-", "−")
            P["MS_" + a + "_SE"] = "%.2f" % ms[k]["se"]
            P["MS_" + a + "_N"] = str(ms[k]["requests"])
    rq = X.get("reader_q", {})
    for q, qa in (("0.8", "80"), ("0.95", "95")):
        for k, a in (("robin-dpo", "DPO"), ("beta0-s025", "B0_25"), ("beta0-s400", "B0_400"), ("robin-grpo", "GRPO")):
            if q in rq:
                P["RQ%s_%s" % (qa, a)] = f3(rq[q][k])
    dd = X["diff_se"]
    def dput(key, pair, m, neg=False):
        if pair in dd:
            v = dd[pair][m]["diff"] * (-1 if neg else 1)
            P[key] = f3(v).replace("-", "−")
            P[key + "_SE"] = f3(dd[pair][m]["se"])
    dput("PAIR_RD", "l11_beta0.01-s200 - beta0-s100", "reader")
    dput("PAIR_OWL", "l11_beta0.01-s200 - beta0-s100", "owl", neg=True)
    dput("D_OWL_GRPO", "robin-grpo - robin-dpo", "owl")
    dput("D_OWL_25", "beta0-s025 - robin-dpo", "owl")
    dput("D_OWL_FLR", "floor-s200 - robin-dpo", "owl")
    dput("D_RD_B016", "l11_beta0.16-s200 - robin-dpo", "reader")
    dput("D_RD_GRPO50", "robin-grpo - beta0-s050", "reader")
    P["DPO_RD4"], P["B0_RD4_25"] = "%.4f" % E["robin-dpo"]["reader"], "%.4f" % E["beta0-s025"]["reader"]
    if ga:
        P["POOL_CAP"] = str(ga["train_pool"]["mentions_pct"]["0.95"])
        P["POOL_FLOOR"] = str(ga["train_pool"]["tokens_pct"]["0.05"])
    for q, qa in (("0.8", "80"), ("0.95", "95")):
        d = rq[q]["s025_minus_start"]
        P["Q%s_D25" % qa], P["Q%s_D25_SE" % qa] = ("%+.3f" % d["diff"]).replace("-", "−"), f3(d["se"])
    osh = X.get("owl_short", {})
    if osh:
        P["OWLS_DPO"], P["OWLS_STR"], P["OWLS_STR_N"] = f3(osh["robin-dpo"]["owl"]), f3(osh["strict-s200"]["owl"]), str(osh["strict-s200"]["n"])
        P["OWLS_DPO_N"] = str(osh["robin-dpo"]["n"])
    dput("D_A3_25", "beta0-s025 - robin-dpo", "all_three")
    P["B0_KLLEN_400"] = "%.0f" % (float(P["B0_KL_400"]) / float(P["B0_KLTOK_400"]))
    P["KL_RATIO"] = "%.0f" % (float(P["B0_KLTOK_400"]) / float(P["GRPO_KLTOK"]))
    P["B0_KLTOK_400S"] = "%.2f" % float(P["B0_KLTOK_400"])
    P["GRPO_KLTOKS"] = "%.3f" % float(P["GRPO_KLTOK"])
    r4p = os.path.join(HERE, "out", "r4.json")
    if os.path.exists(r4p):
        r4 = json.load(open(r4p)); sp = r4["split"]
        P["R4_CHK"] = "%.1f" % (100 * (sp["beta0-s025"]["check"] - sp["robin-dpo"]["check"]) + 1e-9)
        P["R4_OWL"] = "%.1f" % (100 * (sp["robin-dpo"]["owl_ok"] - sp["beta0-s025"]["owl_ok"]) + 1e-9)
        P["RM_SD"] = "%.2f" % r4["rm_sd"]["gold"]
        a, b = sp["robin-dpo"], sp["beta0-s025"]
        P["R4_NCHK"] = str(b["n_check"] - a["n_check"]); P["R4_NFAIL"] = str(b["n_check_not_reader"] - a["n_check_not_reader"])
        P["R4_RD0"], P["R4_RD25"] = str(a["n_reader"]), str(b["n_reader"])
        P["CAP10_FAIL"], P["GOLD_NCHK"] = str(r4["gold_cap10"]["cap_fails"]), str(r4["gold_cap10"]["pass_check"])
        P["RM_DPO_GOLD"] = "%.3f" % r4["rm_dpo_minus_gold"]
        ol = r4["owl_by_len"]
        P["OWLL_DPO"], P["OWLL_STR"] = f3(ol["robin-dpo"]["100-150"]["owl"]), f3(ol["strict-s200"]["100-150"]["owl"])
    z = lambda pair, m: abs(dd[pair][m]["diff"] / dd[pair][m]["se"])
    P["Z_RD_75"] = "%.0f" % z("beta0-s075 - robin-dpo", "reader")
    P["Z_RM_400"] = "%.1f" % z("beta0-s400 - robin-dpo", "rm")
    P["Z_MEN_25"] = "%.0f" % z("beta0-s025 - robin-dpo", "mentions")
    P["Z_OWL_25"] = "%.1f" % z("beta0-s025 - robin-dpo", "owl")
    P["Z_REP_25"] = "%.0f" % z("beta0-s025 - robin-dpo", "repeats")
    P["STR_TOKT1"] = "%.0f" % json.load(open(os.path.join(OUT, "eval_strict-s200.json")))["kl_t1"]["answer_tokens"]
    json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=1, sort_keys=True)
    print("make_data: %d evals, %d prose numbers" % (len(E), len(P)))


if __name__ == "__main__":
    main()

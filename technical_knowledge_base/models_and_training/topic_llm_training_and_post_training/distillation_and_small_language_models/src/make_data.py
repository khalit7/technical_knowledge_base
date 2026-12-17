"""make_data.py: writes parts/22_js_ds_0data.js (window.DSL) and out/prose.json from out/runs/*.json (distil_runs.py),
out/probe.json (probe.py) and the world's numbers.json. Run by build.sh; stdlib only.

out/prose.json maps a key to the text of a number; build.sh's last pass replaces every [[key]] in the built page with it
(an unknown key stops the build), so a number written in the prose is the number in the run logs, rounded once here.
Decimals are rounded half-up with decimal.Decimal, so the text does not depend on the Python version.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.normpath(os.path.join(HERE, "../../src/world"))
RUNS = os.path.join(HERE, "out", "runs")
J = lambda p: json.load(open(p))


def r(v, d=3):
    q = Decimal(1).scaleb(-d) if d > 0 else Decimal(1)
    return str(Decimal(repr(v)).quantize(q, rounding=ROUND_HALF_UP))


def comma(n):
    return f"{int(n):,}"


def main():
    N = J(os.path.join(W, "numbers.json"))
    runs = {}
    for f in sorted(os.listdir(RUNS)):
        if f.endswith(".json"):
            d = J(os.path.join(RUNS, f))
            if "config" not in d:   # owl_samples.json, the generation summary
                continue
            c = d["config"]
            runs[d["name"]] = {"heldout": d["heldout_loss"], "kl": d.get("kl_to_owl"), "wall_s": d["wall_s"],
                               "tokens": c["tokens"], "steps": c["steps"], "seed": c["seed"], "teacher": c.get("teacher"),
                               "teacher_name": c.get("teacher_name"), "temp": c.get("temp"), "alpha": c.get("alpha"),
                               "topk": c.get("topk"), "target": c.get("target", "dist"), "data": c.get("data"),
                               "peak_lr": c["peak_lr"], "params": d["params"],
                               "rows": [[x["step"], x["ce"], x["kd"]] for x in d["rows"]],
                               "evals": [[x["tokens"], x["heldout_loss_512"]] for x in d["evals"]],
                               "heldout_512": d["heldout_loss_512"], "tok_per_s": d["rows"][-1]["tok_per_s"]}
    P = {}
    owl = runs.get("owl-base")
    robin = N["checkpoints"]["robin-base"]["heldout_loss"]
    P["robin_hl"] = r(robin)
    if owl:
        P["owl_hl"] = r(owl["heldout"])
        P["owl_min"] = str(round(owl["wall_s"] / 60))
        P["owl_steps"] = comma(owl["steps"]); P["owl_tokens"] = comma(owl["tokens"])
        P["owl_tps"] = comma(round(owl["tokens"] / owl["wall_s"], -3))
    for name, v in runs.items():
        k = name.replace("-", "_").replace(".", "")
        P[k] = r(v["heldout"])
        if v["kl"] is not None:
            P[k + "_kl"] = r(v["kl"])
        P[k + "_s"] = str(round(v["wall_s"]))
    # the gap closed: (label - distilled) / (label - owl) at the same tokens
    if owl:
        for b in ("25M", "100M", "400M"):
            if f"label-{b}" in runs and f"kd-{b}" in runs:
                L, K, O = runs[f"label-{b}"]["heldout"], runs[f"kd-{b}"]["heldout"], owl["heldout"]
                P[f"gap_{b}"] = r(100 * (L - K) / (L - O), 1)
                P[f"gain_{b}"] = r(L - K)
                P[f"gapsize_{b}"] = r(L - O); P[f"gap_left_{b}"] = r(K - O)
        for name in runs:
            if name.startswith(("kd-100M-", "sample-100M")) or name == "kd-100M":
                L, K, O = runs["label-100M"]["heldout"], runs[name]["heldout"], owl["heldout"]
                P["gap_" + name.replace("-", "_").replace(".", "")] = r(100 * (L - K) / (L - O), 1)
                P["gain_" + name.replace("-", "_").replace(".", "")] = r(L - K)
    # seeds: three a side at 100M
    raw = {}
    for side in ("label", "kd"):
        names = [f"{side}-100M"] + [f"{side}-100M-s{i}" for i in (1, 2)]
        if all(n in runs for n in names):
            v = [runs[n]["heldout"] for n in names]
            m = sum(v) / 3
            sd = math.sqrt(sum((x - m) ** 2 for x in v) / 2)
            P[f"{side}_seeds"] = ", ".join(r(x) for x in v)
            raw[side] = (m, min(v), max(v)); P[f"{side}_mean"] = r(m); P[f"{side}_sd"] = r(sd, 4); P[f"{side}_range"] = r(max(v) - min(v))
            P[f"{side}_min"] = r(min(v)); P[f"{side}_max"] = r(max(v))
    if all(n in runs for n in ("seq-25M", "label-25M", "kd-25M")):
        P["seq_gap"] = r(runs["seq-25M"]["heldout"] - runs["label-25M"]["heldout"]); P["seq_vs_kd"] = r(runs["seq-25M"]["heldout"] - runs["kd-25M"]["heldout"])
    if "sample-100M" in runs:
        P["sample_minus_label"] = r(runs["sample-100M"]["heldout"] - runs["label-100M"]["heldout"])
    if len(raw) == 2:
        P["sep_min"] = r(raw["label"][1] - raw["kd"][2]); P["mean_gain"] = r(raw["label"][0] - raw["kd"][0])
    # label tokens that match the distilled 100M run: interpolate the label runs' held-out loss in log tokens
    lab = sorted((runs[f"label-{b}"]["tokens"], runs[f"label-{b}"]["heldout"]) for b in ("25M", "100M", "400M") if f"label-{b}" in runs)
    if len(lab) == 3:
        for kd in ("kd-25M", "kd-100M"):
            if kd in runs:
                t = runs[kd]["heldout"]
                eq = None
                for (t0, l0), (t1, l1) in zip(lab, lab[1:]):
                    if l1 <= t <= l0:
                        f = (l0 - t) / (l0 - l1)
                        eq = math.exp(math.log(t0) + f * (math.log(t1) - math.log(t0)))
                if eq:
                    P["eq_" + kd.replace("-", "_")] = r(eq / 1e6, 0)
                    P["eqx_" + kd.replace("-", "_")] = r(eq / runs[kd]["tokens"], 1)
                else:
                    P["eq_" + kd.replace("-", "_")] = "beyond 400M"
    if "label-100M" in runs and "kd-100M" in runs and runs["label-100M"]["kl"] and runs["kd-100M"]["kl"]:
        P["kl_cut"] = r(100 * (1 - runs["kd-100M"]["kl"] / runs["label-100M"]["kl"]), 0)
    if "label-100M" in runs and "kd-100M" in runs:
        lr_, kr_ = runs["label-100M"]["rows"][-1], runs["kd-100M"]["rows"][-1]
        P["ce_end_label"] = r(lr_[1]); P["ce_end_kd"] = r(kr_[1]); P["kd_end_kd"] = r(kr_[2])
        for (t, a), (_, b) in zip(runs["label-100M"]["evals"], runs["kd-100M"]["evals"]):
            m = str(round(t / 1e6, 1)).rstrip("0").rstrip(".")
            P[f"ev_label_{m}M"] = r(a); P[f"ev_kd_{m}M"] = r(b); P[f"ev_gain_{m}M"] = r(a - b)
        P["ev_gain_100M"] = r(runs["label-100M"]["heldout_512"] - runs["kd-100M"]["heldout_512"])
        P["slow_kd"] = r(runs["kd-100M"]["wall_s"] / runs["label-100M"]["wall_s"], 1)
    probe = os.path.join(HERE, "out", "probe.json")
    pr = J(probe) if os.path.exists(probe) else None
    if pr:
        for k, m in pr["models"].items():
            kk = k.replace("-", "_")
            P[f"pr_{kk}_ent"] = r(m["mean_entropy_nats"], 2)
            P[f"pr_{kk}_top1"] = r(100 * m["top1_is_true"], 1)
            P[f"pr_{kk}_ptrue"] = r(m["mean_p_true"], 3)
            P[f"pr_{kk}_n90"] = str(m["median_tokens_for_90pct"])
            P[f"pr_{kk}_n90mean"] = r(m["mean_tokens_for_90pct"], 1)
            P[f"pr_{kk}_ppl"] = r(math.exp(m["mean_entropy_nats"]), 1)
        P["pr_positions"] = comma(pr["positions"]); P["pr_rest_owl_T1_c"] = r(100 * (1 - pr["worked"]["rows"]["owl_T1"][-1]), 1)
        wk = pr["worked"]
        P["pr_kl_label"] = r(wk["kl_from_owl"]["label-100M"], 2); P["pr_kl_kd"] = r(wk["kl_from_owl"]["kd-100M"], 2)
        P["pr_true"] = wk["true_piece"]; P["pr_owl_ent"] = r(wk["owl_entropy_nats"], 2)
        for i, nm in enumerate(("owl_T1", "owl_T2", "owl_T4", "label-100M", "kd-100M")):
            row = wk["rows"][nm]; j = wk["token_ids"].index(wk["true"])
            P["pr_ptrue_" + nm.replace("-", "_")] = r(100 * row[j], 1)
            P["pr_ptop_" + nm.replace("-", "_")] = r(100 * row[0], 1)
            P["pr_rest_" + nm.replace("-", "_")] = r(100 * row[-1], 1)
    samp = os.path.join(RUNS, "owl_samples.json")
    sm = J(samp) if os.path.exists(samp) else None
    if sm:
        P["gen_stories"] = comma(sm["stories"]); P["gen_tokens"] = comma(sm["tokens"])
        P["gen_len"] = r(sm["mean_story_tokens"], 0); P["gen_ended"] = r(100 * sm["ended_by_itself"], 1); P["gen_cut"] = r(100 * (1 - sm["ended_by_itself"]), 0)
        P["gen_min"] = str(round(sm["wall_s"] / 60))
    lad = N["ladder"]
    for b in ("pip", "owl", "robin"):
        e = lad[b] if isinstance(lad, dict) else next(x for x in lad if x.get("name") == b)
        P[f"{b}_params"] = comma(e["params"] if "params" in e else e["total"])
    o3 = J(os.path.join(HERE, "../../scaling_laws/src/out/sweep/owl_3e16.json"))
    P["owl3e16_hl"] = r(o3["heldout_loss"]); P["owl3e16_tokens"] = comma(o3["tokens"])

    # review round 1: the last full 100-step means of the two main runs (the final log row averages only steps 6101 to 6103)
    if "label-100M" in runs and "kd-100M" in runs:
        a = next(x for x in runs["label-100M"]["rows"] if x[0] == 6100); b = next(x for x in runs["kd-100M"]["rows"] if x[0] == 6100)
        P["ce100_label"] = r(a[1]); P["ce100_kd"] = r(b[1]); P["ce100_gap"] = r(a[1] - b[1])
        f100 = next(x for x in runs["label-100M"]["rows"] if x[0] == 100); g100 = next(x for x in runs["kd-100M"]["rows"] if x[0] == 100)
        P["ce_step100_gap"] = r(f100[1] - g100[1])
    # Welch t of the three-seed comparison
    if len(raw) == 2:
        import statistics as st
        lv = [runs[n]["heldout"] for n in ("label-100M", "label-100M-s1", "label-100M-s2")]; kv = [runs[n]["heldout"] for n in ("kd-100M", "kd-100M-s1", "kd-100M-s2")]
        t = (st.mean(lv) - st.mean(kv)) / math.sqrt(st.variance(lv) / 3 + st.variance(kv) / 3)
        P["welch_t"] = r(t, 1)
        lr_, kr_ = [round(v, 3) for v in lv], [round(v, 3) for v in kv]
        P["welch_t_r"] = r((st.mean(lr_) - st.mean(kr_)) / math.sqrt(st.variance(lr_) / 3 + st.variance(kr_) / 3), 1)
    # review round 1: tokens worth by a fit L(D) = E + A D^-b through the three label runs (exact: three points, three numbers)
    if len(lab) == 3:
        (d0, l0), (d1, l1), (d2, l2) = lab
        def ratio(b):  # (l0 - l1) / (l1 - l2) as the power law predicts, minus the measured one
            return (d0 ** -b - d1 ** -b) / (d1 ** -b - d2 ** -b) - (l0 - l1) / (l1 - l2)
        lo, hi = 0.05, 3.0
        for _ in range(200):
            mid = (lo + hi) / 2
            if ratio(lo) * ratio(mid) <= 0: hi = mid
            else: lo = mid
        bb = (lo + hi) / 2; A = (l0 - l1) / (d0 ** -bb - d1 ** -bb); E = l0 - A * d0 ** -bb
        P["fit_E"] = r(E); P["fit_b"] = r(bb); P["fit_A"] = comma(round(A)); P["fit_4b"] = r(4 ** bb, 1)
        if "label-100M" in runs and "kd-100M" in runs:   # review round 5: the gain as a share of what more label text could ever buy
            reach = runs["label-100M"]["heldout"] - E
            P["reach_100M"] = r(reach); P["reach_share"] = r(100 * (runs["label-100M"]["heldout"] - runs["kd-100M"]["heldout"]) / reach, 0)
        for kd in ("kd-25M", "kd-100M"):
            if kd in runs:
                D = (A / (runs[kd]["heldout"] - E)) ** (1 / bb)
                P["fit_eq_" + kd.replace("-", "_")] = r(D / 1e6, 0); P["fit_eqx_" + kd.replace("-", "_")] = r(D / runs[kd]["tokens"], 1)
    # review round 1: throughput in TFLOP/s from the logged wall times (forward 2N + attention 4 L T d per token, training 3 times that)
    lad = N["ladder"]
    def fl(size):
        e = lad[size]; return 2 * e["params"] + 4 * e["n_layer"] * 256 * e["d_model"]
    if "label-100M" in runs and "kd-100M" in runs and owl:
        tl, tk = runs["label-100M"], runs["kd-100M"]
        P["tf_pip"] = r(3 * fl("pip") * tl["tokens"] / tl["wall_s"] / 1e12, 0)
        P["tf_owl_fwd"] = r(fl("owl") * tk["tokens"] / (tk["wall_s"] - tl["wall_s"]) / 1e12, 0)
        P["tf_owl_train"] = r(3 * fl("owl") * owl["tokens"] / owl["wall_s"] / 1e12, 0)
        P["flop_ratio"] = r((3 * fl("pip") + fl("owl")) / (3 * fl("pip")), 0)
    wj = os.path.join(HERE, "out", "wow.json")
    if os.path.exists(wj):
        WJ = J(wj); P["wow_n"] = comma(WJ["n"]); P["wow_comma"] = r(100 * WJ["next"][0][1], 0); P["wow_bang"] = r(100 * WJ["next"][1][1], 0)
    if "label-100M" in runs and "kd-100M" in runs:
        P["flop_ratio_w"] = r(1 + 2 * lad["owl"]["params"] / (6 * lad["pip"]["params"]), 0)   # weights only, no attention
    # review round 3: equal compute (FLOPs as above: training 3 x forward; the distilled step adds owl's forward)
    if all(n in runs for n in ("label-400M", "kd-100M")) and owl:
        f400 = 3 * fl("pip") * runs["label-400M"]["tokens"]; fkd = (3 * fl("pip") + fl("owl")) * runs["kd-100M"]["tokens"]
        fowl = 3 * fl("owl") * owl["tokens"]
        sci = lambda v: (lambda m, e: m + " × 10<sup>" + str(int(e)) + "</sup>")(*f"{v:.1e}".split("e+"))
        P["fl_400"] = sci(f400); P["fl_kd"] = sci(fkd); P["fl_owl"] = sci(fowl)
        P["fl_ratio"] = r(fkd / f400, 1); P["wall_ratio"] = r(runs["kd-100M"]["wall_s"] / runs["label-400M"]["wall_s"], 1)
        P["wall_l400"] = r(runs["label-400M"]["wall_s"], 1); P["wall_kd100"] = r(runs["kd-100M"]["wall_s"], 1)
        P["owl_fwd_x"] = r(2 * lad["owl"]["params"] / (6 * lad["pip"]["params"]), 0)
        # review round 4: why 20 and not 23, and the totals against 6ND
        att = lambda z: 4 * lad[z]["n_layer"] * 256 * lad[z]["d_model"]
        P["attn_pip"] = r(100 * att("pip") / (2 * lad["pip"]["params"]), 0); P["attn_owl"] = r(100 * att("owl") / (2 * lad["owl"]["params"]), 0)
        flc = lambda z: 2 * lad[z]["params"] + att(z) / 2
        P["flop_ratio_c"] = r((3 * flc("pip") + flc("owl")) / (3 * flc("pip")), 1)
        P["flop_ratio_1"] = r((3 * fl("pip") + fl("owl")) / (3 * fl("pip")), 1); P["flop_ratio_w1"] = r(1 + 2 * lad["owl"]["params"] / (6 * lad["pip"]["params"]), 1)
        P["owl_work_x"] = r(fl("owl") / (3 * fl("pip")), 1)
        tp = 3 * fl("pip") * runs["label-100M"]["tokens"] / runs["label-100M"]["wall_s"]; to = fl("owl") * runs["kd-100M"]["tokens"] / (runs["kd-100M"]["wall_s"] - runs["label-100M"]["wall_s"])
        P["owl_time_x"] = r(fl("owl") / (3 * fl("pip")) * tp / to, 0); P["time_pred"] = r(1 + fl("owl") / (3 * fl("pip")) * tp / to, 1)
        P["fl_400_6nd"] = sci(6 * lad["pip"]["params"] * runs["label-400M"]["tokens"]); P["fl_owl_6nd"] = sci(6 * lad["owl"]["params"] * owl["tokens"])
        P["fl_pip_x"] = r(fl("pip") / (2 * lad["pip"]["params"]), 2); P["fl_owl_x"] = r(fl("owl") / (2 * lad["owl"]["params"]), 2)
    wo = os.path.join(HERE, "out", "wow_owl.json")   # review round 5: owl-base at every validation ' said, "Wow'
    if os.path.exists(wo):
        WO = J(wo); mid = [x for x in WO["bins"] if x["lo"] == 0.3][0]
        P["wo_n"] = comma(WO["n"]); P["wo_owl"] = r(100 * WO["owl_comma"], 1); P["wo_data"] = r(100 * WO["data_comma"], 1)
        P["wo_mid_n"] = comma(mid["n"]); P["wo_mid_act"] = r(100 * mid["actual"], 0)
    pp = os.path.join(HERE, "out", "perpos.json")   # final polish: per-position KL, label-100M against kd-100M
    if os.path.exists(pp):
        PP = J(pp); P["pp_share"] = r(100 * PP["share_kd_closer"], 0); P["pp_n"] = comma(PP["n"])
    if all(n in runs for n in ("label-25M", "label-100M", "label-400M")):
        P["lab_buy_1"] = r(runs["label-25M"]["heldout"] - runs["label-100M"]["heldout"]); P["lab_buy_2"] = r(runs["label-100M"]["heldout"] - runs["label-400M"]["heldout"]); P["lab_buy_x"] = r((runs["label-25M"]["heldout"] - runs["label-100M"]["heldout"]) / (runs["label-100M"]["heldout"] - runs["label-400M"]["heldout"]), 1)
    t8 = os.path.join(HERE, "out", "top8.json")
    if os.path.exists(t8):
        T8 = J(t8)
        P["t8_mass"] = r(100 * T8["owl_top8_mass"], 1); P["t8_out"] = r(100 * T8["share_outside"], 1)
        P["t8_in_top8"] = r(T8["kd-100M-top8"]["nll_inside"]); P["t8_in_kd"] = r(T8["kd-100M"]["nll_inside"])
        P["t8_out_top8"] = r(T8["kd-100M-top8"]["nll_outside"], 2); P["t8_out_kd"] = r(T8["kd-100M"]["nll_outside"], 2)
        dd = T8["kd-100M-top8"]["nll_outside"] - T8["kd-100M"]["nll_outside"]
        P["t8_net"] = r(T8["kd-100M-top8"]["nll_all"] - T8["kd-100M"]["nll_all"]); P["t8_out_diff"] = r(dd, 2); P["t8_cost"] = r(T8["share_outside"] * dd, 3)
        P["t8_tail_top8"] = r(100 * T8["kd-100M-top8"]["mass_outside_owl_top8"], 1); P["t8_tail_kd"] = r(100 * T8["kd-100M"]["mass_outside_owl_top8"], 1)
    P["n_pip_runs"] = str(sum(1 for n in runs if n != "owl-base"))
    P["pip_max_min"] = str(math.ceil(max(v["wall_s"] for n, v in runs.items() if n != "owl-base") / 60))
    data = {"teachers": {"owl3e16": o3["heldout_loss"]}, "runs": runs, "probe": pr, "samples": sm, "prose": P, "robin_hl": robin}
    out = os.path.join(HERE, "parts", "22_js_ds_0data.js")
    with open(out, "w") as f:
        f.write("// written by src/make_data.py from src/out/ and the world's numbers.json; do not edit by hand\n")
        f.write("window.DSL=" + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n")
    json.dump(P, open(os.path.join(HERE, "out", "prose.json"), "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()

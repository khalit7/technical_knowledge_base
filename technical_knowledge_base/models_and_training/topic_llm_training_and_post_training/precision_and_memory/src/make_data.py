"""make_data.py: writes parts/22_js_pm_0data.js (window.PMD) from out/*.json (measure.py's results). Run by build.sh."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
O = lambda n: json.load(open(os.path.join(HERE, "out", n + ".json")))


def rnd(x, d=5):
    if isinstance(x, float):
        return float(f"{x:.{d}g}")
    if isinstance(x, list):
        return [rnd(v, d) for v in x]
    if isinstance(x, dict):
        return {k: rnd(v, d) for k, v in x.items()}
    return x


D = {"formats": O("formats")}
for name in ["ledger", "underflow", "runs", "batch", "speed", "band", "r1extra", "r2"]:
    p = os.path.join(HERE, "out", name + ".json")
    if os.path.exists(p):
        D[name] = O(name)
if "runs" in D:   # loss curves only: every 10th step's row is enough for the figure (every row kept in out/runs.json)
    for r in D["runs"]["runs"].values():
        r["rows"] = [row for row in r["rows"] if row[0] % 30 == 0]


# ------------------------------------------------------------------------------------------------ the page's measured numbers
# Every [[key]] in parts/ is replaced at build time by out/page_numbers.json, computed here from out/*.json only.
from decimal import Decimal, ROUND_HALF_UP

N = {}
def f(x, d):      # fixed decimals, half-up (exact, independent of float repr)
    q = Decimal(1).scaleb(-d)
    v = Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    s = f"{v:,.{d}f}"
    return s.replace("-", "−")
def pct(x, d=1):
    return f(100 * x, d) + "%"
def sci(x, d=1):
    m, e = f"{x:.{d}e}".split("e")
    return f"{m} × 10<sup>{'−' if int(e) < 0 else ''}{abs(int(e))}</sup>"
GBf = lambda mib: mib * 2 ** 20 / 1e9
MBf = lambda mib: mib * 2 ** 20 / 1e6

if "ledger" in D:
    L = D["ledger"]["runs"]
    get = lambda size, prec, ck=False: next(r for r in L if r["size"] == size and r["prec"] == prec and r["ckpt"] == ck)
    h = get("heron", "bf16"); s = h["steps"][2]
    w = GBf(h["weights_MiB"]); st = GBf(s["start"])
    N.update(h_w_gb=f(w, 2), h_adam_gb=f(st - w, 2), h_static_gb=f(st, 2),
             h_act_gb=f(GBf(s["after_forward"]) - st, 2), h_grad_gb=f(GBf(s["after_backward"]) - st, 2),
             h_peak_bf16_64_gb=f(GBf(s["peak"]), 1), h_after_step_gb=f(GBf(s["after_step"]), 2),
             h_peak_ratio=f(GBf(s["peak"]) / 0.41176, 0))
    N["h_peak_where"] = ("early in the backward pass, when the first gradients exist and most activations are still held"
                         if s["peak_backward"] >= max(s["peak_forward"], s["peak_step"]) else
                         "at the end of the forward pass" if s["peak_forward"] >= s["peak_step"] else "during the optimiser step")
    hp = get("heron", "bf16pure"); N["h_pure_static_gb"] = f(GBf(hp["steps"][2]["start"]), 2)
    hc = get("heron", "bf16", True); N["h_peak_ckpt_64_gb"] = f(GBf(hc["steps"][2]["peak"]), 1)
    wr = get("wren", "bf16"); ws = wr["steps"][2]
    N["w_states_mb"] = f(MBf(ws["after_step"]), 0)
    # saved tensors, by kind
    def blocks(run):
        sv = run["steps"][2]["saved_MiB"]; nl = D["ledger"]["shapes"][run["size"]]["layers"]
        blk = {k.split(" | ")[1]: v / nl for k, v in sv.items() if k.startswith("block |")}
        out = {k.split(" | ")[1]: v for k, v in sv.items() if k.startswith("outside |")}
        wc = sum(v for k, v in sv.items() if "copies of weights" in k)
        return blk, out, wc
    hb, ho, hwc = blocks(h)
    sh = D["ledger"]["shapes"]["heron"]; sbh = 64 * 256 * sh["d"]
    layer = sum(hb.values()); N["h_layer_mb"] = f(MBf(layer), 0)
    c = layer * 2 ** 20 / sbh; N["act_c"] = f(c, 0)
    logit = ho.get("other float32", 0)   # the fp32 logits the loss keeps (64 x 256 x 4,160 x 4 bytes)
    N["h_logit_mb"] = f(MBf(logit), 0)
    acttot = sum(v for k, v in h["steps"][2]["saved_MiB"].items() if "weights" not in k)
    N["h_act_total_gb"] = f(GBf(acttot), 1); N["h_act_256_gb"] = f(GBf(acttot) * 4, 1)
    N["h_wcopy_mb"] = f(MBf(hwc), 0)
    N["h_blocks_gb"] = f(GBf(layer * sh["layers"]), 2); N["h_lnf_mb"] = f(MBf(ho.get("LayerNorm float32", 0)), 0)
    N["h_head_mb"] = f(MBf(ho.get("lm_head bfloat16", 0)), 0)
    hf = get("heron", "fp32"); hfb, _, _ = blocks(hf); N["act_c_fp32"] = f(sum(hfb.values()) * 2 ** 20 / sbh, 0)
    N["h_act_fp32_gb"] = f(GBf(sum(v for k, v in hf["steps"][2]["saved_MiB"].items() if "weights" not in k)), 1)
    wb, wo, _ = blocks(wr)
    N["w_blocks_meas_mb"] = f(MBf(sum(wb.values()) * 6), 0)
    N["w_blocks_pred_mb"] = f(float(N["act_c"]) * 64 * 256 * 256 * 6 / 1e6, 0)
    N["w_logit_mb"] = f(MBf(wo.get("other float32", 0)), 0)
    LAB = {"Linear bfloat16": "linear layers' inputs", "LayerNorm float32": "layer norms' inputs", "Attention bfloat16": "attention: q, k, v, output",
           "FFN bfloat16": "GELU's input (4 × wide)", "Attention float32": "attention's row statistics"}
    D["blockKinds"] = sorted([[LAB.get(k, k), MBf(v), "fp32" if "float32" in k else "bf16"] for k, v in hb.items() if MBf(v) >= 1], key=lambda x: -x[1])
    N["h_wcopy_gb"] = f(GBf(hwc), 1)
    N["h_lin_mb"] = f(MBf(hb["Linear bfloat16"]), 0); N["h_ln_mb"] = f(MBf(hb["LayerNorm float32"]), 0); N["h_ffn_mb"] = f(MBf(hb["FFN bfloat16"]), 0)
    N["h_actcopy_gb"] = f(GBf(s["after_forward"]) - st, 1)
    N["h_actcopy_gb2"] = f(GBf(s["after_forward"]) - st, 2); N["h_peak2"] = f(GBf(s["peak"]), 2)
    D["outsideKinds"] = {k: MBf(v) for k, v in ho.items()}
    N["act_kinds_caption"] = "; ".join(f"{k} ({t}) {f(v, 0)} MB" for k, v, t in D["blockKinds"]) + f"; in all {N['h_layer_mb']} MB."
    N["act_kinds_table"] = N["act_kinds_caption"]
    N["w_ledger_sentence"] = (f"weights {f(MBf(wr['weights_MiB']), 0)}; weights and Adam state {f(MBf(ws['start']), 0)}; "
                              f"after forward {f(MBf(ws['after_forward']), 0)}; after backward {f(MBf(ws['after_backward']), 0)}; "
                              f"peak {f(MBf(ws['peak']), 0)} (fp32: {f(MBf(get('wren','fp32')['steps'][2]['peak']), 0)}; "
                              f"with checkpointing: {f(MBf(get('wren','bf16',True)['steps'][2]['peak']), 0)}).")


if "underflow" in D:
    U = D["underflow"]; w, r = U["wren at birth"], U["robin-base"]
    def sc(x):
        m, e = f"{x:.1e}".split("e"); return f"{m} × 10<sup>−{abs(int(e))}</sup>"
    N.update(uf_w_zero_pct=pct(w["fp16_scale_1"]["logit_grad_zeroed"]), uf_r_zero_pct=pct(r["fp16_scale_1"]["logit_grad_zeroed"]),
             uf_w_pcos=f(w["fp16_scale_1"]["param_grad_cos"], 3), uf_r_pcos=f(r["fp16_scale_1"]["param_grad_cos"], 3),
             uf_r_pzero_pct=pct(r["fp16_scale_1"]["param_grad_zeroed"]),
             uf_r_s16_zero_pct=pct(r["fp16_scale_65536"]["logit_grad_zeroed"], 0), uf_r_s16_pcos=f(r["fp16_scale_65536"]["param_grad_cos"], 6),
             uf_w_tgt=sc(w["logit_grad_target_median"]))
    for nm, m in [("w", w), ("r", r)]:
        for q in ["0.01", "0.1", "0.5", "0.9", "0.99"]:
            N[f"uf_{nm}_q{q[2:].ljust(2,'0') if q != '0.1' else '10'}"] = sc(m["logit_grad_quantiles"][q])
    rows = []
    for label, m in [("wren at birth", w), ("robin-base", r)]:
        for k, name in [("fp16_scale_1", "fp16, no scale"), ("fp16_scale_1024", "fp16, × 1,024"), ("fp16_scale_65536", "fp16, × 65,536"), ("bf16_scale_1", "bf16, no scale")]:
            x = m[k]
            rows.append(f"<tr><td>{label}</td><td>{name}</td><td>{pct(x['logit_grad_zeroed'])}</td><td>{f(x['logit_grad_cos'], 5)}</td><td>{f(x['param_grad_cos'], 5)}</td></tr>")
    N["uf_table_rows"] = "".join(rows)

if "runs" in D:
    RR = json.load(open(os.path.join(HERE, "out", "runs.json")))["runs"]   # unthinned
    p32 = RR["fp32"]["probes"][-1]
    N.update(r_late_step=f"{p32['step']:,}", r_late_lr=f(p32["lr"], 4), r_fp32_move_late=f(p32["median_move"], 6),
             r_fp32_wt_late=f(p32["median_abs_weight"], 3), r_fp32_lost_late_pct=pct(p32["frac_moves_under_half_bf16_gap"], 0),
             r_fp32_lost_first_pct=pct(RR["fp32"]["probes"][0]["frac_moves_under_half_bf16_gap"], 0))
    for k, key in [("fp32", "r_fp32_heldout"), ("bf16", "r_bf16_heldout"), ("bf16pure", "r_pure_heldout"), ("fp16", "r_fp16_heldout"), ("fp16scaled", "r_fp16s_heldout")]:
        if k in RR: N[key] = f(RR[k]["heldout"], 3)
    if "bf16pure" in RR:
        pp = RR["bf16pure"]["probes"]
        N["r_pure_unch_late_pct"] = pct(pp[-1]["unchanged_frac"], 0)
        N["r_pure_unch_list"] = ", ".join(pct(p["unchanged_frac"], 0) for p in pp)
    HK = "heldout_fp32" if all("heldout_fp32" in r for r in RR.values()) else "heldout"   # round 1: fp32 scoring
    N["r_mixed_vs_fp32"] = f"{f(RR['bf16'][HK], 4)} against {f(RR['fp32'][HK], 4)}"
    N["r_pure_gap"] = f(RR["bf16pure"][HK] - RR["bf16"][HK], 3)
    N["r_pure_unch_first_pct"] = pct(RR["bf16pure"]["probes"][0]["unchanged_frac"], 0)
    N["r_fp16_gap"] = f(RR["fp16"][HK] - RR["bf16"][HK], 1)
    if "fp16" in RR:
        N["r_fp16_train_end"] = f(RR["fp16"]["rows"][-1][1], 2)
    if "fp16scaled" in RR:
        fs = RR["fp16scaled"]
        N["r_fp16s_skipped"] = str(fs["skipped_steps"]); N["r_fp16s_final_scale"] = f"{int(fs['final_scale']):,}"
        N["r_fp16s_scales"] = ", ".join(f"{int(x):,}" for x in fs["scale_every_100"])

if "batch" in D:
    B = D["batch"]; rows = B["rows"]
    def pk(prec, ck, b):
        r = next((x for x in rows if x["prec"] == prec and x["ckpt"] == ck and x["batch"] == b), None)
        return None if r is None or r["oom"] else GBf(r["peak_MiB"])
    def oomb(prec, ck):
        r = next((x for x in rows if x["prec"] == prec and x["ckpt"] == ck and x["oom"]), None)
        return r["batch"] if r else None
    fo, bo = oomb("fp32", False), oomb("bf16", False)
    N["ck_fp32_limit"] = f"batch 64 already peaks at {f(pk('fp32', False, 64), 1)} GB and {fo} windows do not fit"
    N["ck_bf16_limit"] = f"{bo // 2} windows fit at {f(pk('bf16', False, bo // 2), 1)} GB and {bo} do not"
    mx = max(x["batch"] for x in rows if x["prec"] == "bf16" and x["ckpt"] and not x["oom"])
    N["ck_ckpt_limit"] = f"even {mx} windows ({mx * 256:,} tokens a step) fit, at {f(pk('bf16', True, mx), 1)} GB"
    N["ck_ckpt_limit_short"] = f"{mx} windows fit in {f(pk('bf16', True, mx), 1)} GB (without: at most {bo // 2})"
    N["h_fp32_64_gb"] = f(pk("fp32", False, 64), 1); N["h_fp32_oom_b"] = str(fo)
    N["h_open_oom"] = f"with every number in 32 bits, a batch of {fo} windows does not fit the GPU at all."
    t0, t1 = B["time"][0]["step_s"], B["time"][1]["step_s"]
    N.update(ck_t0=f(t0, 3), ck_t1=f(t1, 3), ck_time_ratio=f(t1 / t0, 2))
    cap = []
    for prec, ck, nm in [("fp32", False, "fp32"), ("bf16", False, "mixed"), ("bf16", True, "mixed + checkpointing")]:
        cap.append(nm + ": " + ", ".join(f"{x['batch']} → " + ("does not fit" if x["oom"] else f(GBf(x['peak_MiB']), 1)) for x in rows if x["prec"] == prec and x["ckpt"] == ck))
    N["ck_table_caption"] = "; ".join(cap) + " (GB)"
    N["gpu_total_gb"] = f(GBf(B["total_MiB"]), 1)

if "speed" in D:
    S = D["speed"]; PEAK = {"bf16": 209.5e12, "fp32": 104.8e12}
    def row(size, prec, tf32=False, comp=False, fused=True, foreach=None):
        return next(r for r in S["rows"] if r["size"] == size and r["prec"] == prec and r["tf32"] == tf32 and r["compile"] == comp
                    and r["fused"] == fused and (fused or r["foreach"] == foreach))
    FL = S["flops_per_step"]
    def mfu(r):
        return FL[r["size"]] / r["step_s"] / PEAK["bf16" if r["prec"] == "bf16" else "fp32"]
    for sz in ["wren", "robin", "heron"]:
        rb = row(sz, "bf16"); N[f"sp_{sz}_bf16_toks"] = f"{rb['tok_per_s']:,.0f}".replace(",", ",")
        N[f"sp_{sz}_bf16_toks"] = f(rb["tok_per_s"] / 1e6, 2) + " million" if rb["tok_per_s"] > 1e6 else f"{round(rb['tok_per_s'], -3):,.0f}"
        N[f"mfu_{sz}_bf16"] = pct(mfu(rb), 0)
        N[f"fl_{sz}"] = sci(FL[sz], 2)
        N[f"sp_{sz}_bf16_vs_fp32"] = f(row(sz, "fp32")["step_s"] / rb["step_s"], 1)
    N["fl_heron_short"] = sci(FL["heron"], 2)
    N["sp_heron_bf16_step"] = f(row("heron", "bf16")["step_s"], 4)
    N["mfu_heron_cmp"] = pct(mfu(row("heron", "bf16", comp=True)), 0)
    M = S["matmul_tflops"]
    N.update(mm_bf16=f(M["bf16"], 0), mm_fp16=f(M["fp16"], 0), mm_tf32=f(M["tf32"], 0), mm_fp32=f(M["fp32"], 0), mm_bf16_pct=pct(M["bf16"] / 209.5, 0))
    for sz in ["wren", "heron"]:
        a, c = row(sz, "bf16"), row(sz, "bf16", comp=True)
        N[f"cmp_{sz}_speedup"] = f(a["step_s"] / c["step_s"], 2)
        N[f"cmp_{sz}_mem"] = f(GBf(a["peak_MiB"]), 2) + " to " + f(GBf(c["peak_MiB"]), 2)
        N[f"cmp_{sz}_first"] = f(c["first_step_s"], 1)
        N[f"opt_{sz}_fused"] = f(row(sz, "bf16")["opt_s"] * 1000, 2)
        N[f"opt_{sz}_foreach"] = f(row(sz, "bf16", fused=False, foreach=True)["opt_s"] * 1000, 2)
        N[f"opt_{sz}_loop"] = f(row(sz, "bf16", fused=False, foreach=False)["opt_s"] * 1000, 2)
    N["cmp_heron_effect"] = f"cut the step from {f(row('heron','bf16')['step_s']*1000,0)} to {f(row('heron','bf16',comp=True)['step_s']*1000,0)} ms ({N['cmp_heron_speedup']} times faster) and the peak memory from {N['cmp_heron_mem']} GB"
    N["cmp_wren_effect"] = f"from {f(row('wren','bf16')['step_s']*1000,1)} to {f(row('wren','bf16',comp=True)['step_s']*1000,1)} ms ({N['cmp_wren_speedup']} times) and {N['cmp_wren_mem']} GB"
    N["cmp_mem_short"] = f"heron peak {N['cmp_heron_mem']} GB"
    N["cmp_time_short"] = f"{N['cmp_heron_speedup']}× on heron, {N['cmp_wren_speedup']}× on wren"
    N["mfu_heron_vs_mm"] = pct(FL["heron"] / row("heron", "bf16")["step_s"] / (M["bf16"] * 1e12), 0)
    N["mfu_wren_vs_mm"] = pct(FL["wren"] / row("wren", "bf16")["step_s"] / (M["bf16"] * 1e12), 0)
    rows = []
    for r in S["rows"]:
        nm = ("fp32" + (" + TF32" if r["tf32"] else "")) if r["prec"] == "fp32" else ("bf16" + (" + compile" if r["compile"] else ""))
        nm += "" if r["fused"] else (", AdamW foreach" if r["foreach"] else ", AdamW one tensor at a time")
        rows.append(f"<tr><td>{r['size']}</td><td>{nm}</td><td>{f(r['step_s'] * 1000, 1)}</td><td>{r['tok_per_s']:,.0f}</td><td>{f(r['opt_s'] * 1000, 2)}</td><td>{f(GBf(r['peak_MiB']), 2)}</td><td>{pct(mfu(r), 0)}</td></tr>")
    N["sp_table_rows"] = "".join(rows)
    cap = []
    sp = {}
    for sz in ["wren", "robin", "heron"]:
        sp[sz] = {}
        parts = []
        for key, kw, nm in [("fp32", {}, "fp32"), ("tf32", {"tf32": True}, "TF32"), ("bf16", {}, "bf16"), ("compile", {"comp": True}, "bf16 + compile")]:
            r = row(sz, "fp32" if key in ("fp32", "tf32") else "bf16", **kw)
            sp[sz][key] = {"mfu": mfu(r), "tok": r["tok_per_s"]}
            parts.append(f"{nm} {r['tok_per_s'] / 1e3:,.0f}k tokens/s, MFU {pct(mfu(r), 0)}")
        cap.append(sz + ": " + "; ".join(parts))
    D["speedRows"] = sp
    N["sp_caption"] = ". ".join(cap)

if "band" in D:   # round 1: the fp16 rounding of wren's birth logit gradient, on CPU (band.py)
    bd = D["band"]
    N["band_up_pct"] = pct(bd["rounded_up_to_min_frac"], 2)
    N["bd_zero_pct"] = pct(bd["zeroed_frac_of_nonzero"], 1)
    def sc2(x):
        m, e = f"{abs(x):.1e}".split("e"); return ("−" if x < 0 else "") + f"{m} × 10<sup>−{abs(int(e))}</sup>"
    N["bd_tgt"] = sc2(bd["target_grad_mean"]); N["bd_tgt_abs"] = sc2(abs(bd["target_grad_mean"])); N["bd_wrong32"] = sc2(bd["wrong_rows_sum_fp32_mean"])
    N["bd_wrong16"] = sc2(bd["wrong_rows_sum_fp16_mean"]); N["bd_rowsum16"] = sc2(bd["row_sum_fp16_mean"])
    N["bd_wrong_lost_pct"] = pct(1 - bd["wrong_rows_sum_fp16_mean"] / bd["wrong_rows_sum_fp32_mean"], 0)

if "runs" in D and all("heldout_fp32" in r for r in D["runs"]["runs"].values()):   # round 1: fp32 scoring and the logit probes
    RR1 = json.load(open(os.path.join(HERE, "out", "runs.json")))["runs"]
    for k, key in [("fp32", "r_fp32_heldout32"), ("bf16", "r_bf16_heldout32"), ("bf16pure", "r_pure_heldout32"), ("fp16", "r_fp16_heldout32"), ("fp16scaled", "r_fp16s_heldout32")]:
        N[key] = f(RR1[k]["heldout_fp32"], 3)
    N["r_fp16_gap32"] = f(RR1["fp16"]["heldout_fp32"] - RR1["bf16"]["heldout_fp32"], 1)
    N["r_fp16_scoring_extra"] = f(RR1["fp16"]["heldout"] - RR1["fp16"]["heldout_fp32"], 2)
    N["r_others_score_diff4"] = f(max(abs(RR1[k]["heldout"] - RR1[k]["heldout_fp32"]) for k in ["fp32", "bf16", "bf16pure", "fp16scaled"]), 4)
    N["r_others_score_diff"] = f(max(abs(RR1[k]["heldout"] - RR1[k]["heldout_fp32"]) for k in ["fp32", "bf16", "bf16pure", "fp16scaled"]), 3)
    lp = {k: RR1[k]["logit_probes"] for k in RR1}
    N["lp_fp16_first"] = f(lp["fp16"][0]["logit_mean"], 2); N["lp_fp16_last"] = f(lp["fp16"][-1]["logit_mean"], 0)
    N["lp_fp16_max"] = f(lp["fp16"][-1]["logit_max"], 0)
    N["lp_bf16_last"] = f(lp["bf16"][-1]["logit_mean"], 1); N["lp_fp16s_last"] = f(lp["fp16scaled"][-1]["logit_mean"], 1)
    N["lp_fp16_rowsum_first"] = sc(abs(lp["fp16"][0]["row_sum_mean"])) if False else f"{lp['fp16'][0]['row_sum_mean']:.1e}"
    N["lp_fp16_mid_step"] = f"{lp['fp16'][4]['step']:,}"; N["lp_fp16_mid"] = f(lp["fp16"][4]["logit_mean"], 0)
    D["logitDrift"] = {k: [[p["step"], p["logit_mean"]] for p in lp[k]] for k in ["fp32", "bf16", "fp16", "fp16scaled"]}

if "speed" in D:   # round 1: attention's share beyond 6N, the fp32 product's share of its peak, the robin-base check
    SH = D["ledger"]["shapes"]
    att = {sz: 12 * SH[sz]["layers"] * 256 * SH[sz]["d"] / (6 * SH[sz]["params"]) for sz in SH}
    for sz in att: N[f"att_{sz}_pct"] = pct(att[sz], 0)
    N["mm_fp32_pct"] = pct(D["speed"]["matmul_tflops"]["fp32"] / 104.8, 1)
    N["mm_fp32_1"] = f(D["speed"]["matmul_tflops"]["fp32"], 1); N["mm_tf32_pct"] = pct(D["speed"]["matmul_tflops"]["tf32"] / 104.8, 0)
    run_mfu = 6 * 27435520 * 485801984 / 720 / 209.5e12   # robin-base's pretraining (the world's numbers.json): 720 s, 485,801,984 tokens
    N["robin_chk_mfu"] = pct(run_mfu * (1 + att["robin"]), 0)
if "r1extra" in D:
    X = D["r1extra"]
    clk = [int(r.split(",")[0]) for r in X["matmul_load"]["nvidia_smi_sm_maxsm_temp_power"]][2:]   # sustained: from the third sample, at the 600 W limit
    clk = [sum(clk) / len(clk)]
    N["clk_sm"] = f(sorted(clk)[len(clk) // 2] / 1000, 2)
    clk_all = [int(r.split(",")[0]) for r in X["matmul_load"]["nvidia_smi_sm_maxsm_temp_power"]]
    N["clk_first"] = f(clk_all[0] / 1000, 2); N["clk_need"] = f(D["speed"]["matmul_tflops"]["bf16"] / 209.5 * 2.41, 2)
    N["clk_sus_pct"] = pct(X["matmul_load"]["tflops"] / (209.5 * sorted(clk)[len(clk) // 2] / 1000 / 2.41), 0)
    N["clk_pred"] = f(209.5 * sorted(clk)[len(clk) // 2] / 1000 / 2.41, 0)
    N["clk_load_tflops"] = f(X["matmul_load"]["tflops"], 0)
    def mb(sz, b):
        r = next(r for r in X["batch_rows"] if r["size"] == sz and r["batch"] == b)
        return X["flops_per_token"][sz] * r["tok_per_s"] / 209.5e12
    N["mb_lo"] = "8"
    for sz in ["wren", "heron"]:
        N[f"mb_{sz}_lo"] = pct(mb(sz, 8), 0); N[f"mb_{sz}_64"] = pct(mb(sz, 64), 0)
    D["mfuBatch"] = {sz: [[r["batch"], X["flops_per_token"][sz] * r["tok_per_s"] / 209.5e12] for r in X["batch_rows"] if r["size"] == sz] for sz in ["wren", "heron"]}

if "ledger" in D:   # round 2: what the peaks are made of
    def lrun(size, prec, ck):
        return next(r for r in D["ledger"]["runs"] if r["size"] == size and r["prec"] == prec and r["ckpt"] == ck)["steps"][2]
    a, c = lrun("heron", "bf16", False), lrun("heron", "bf16", True)
    N["h_peak_over_fwd_gb"] = f(GBf(a["peak"] - a["after_forward"]), 2)
    N["ck_static_gb"] = f(GBf(c["start"]), 2); N["ck_kept_gb"] = f(GBf(c["after_forward"] - c["start"]), 2)
    N["ck_temp_gb"] = f(GBf(c["peak_forward"] - c["after_forward"]), 2)

if "r2" in D:   # round 2: the two mechanisms of the unscaled fp16 run, tested
    Z = D["r2"]; u, sc_, hd = Z["fp16"], Z["fp16scaled"], Z["fp16head32"]
    N.update(m_unsc=f(u["heldout_fp32"], 3), m_scaled=f(sc_["heldout_fp32"], 3), m_head=f(hd["heldout_fp32"], 3),
             m_head_share=pct((u["heldout_fp32"] - hd["heldout_fp32"]) / (u["heldout_fp32"] - sc_["heldout_fp32"]), 0),
             m_rest=f(hd["heldout_fp32"] - sc_["heldout_fp32"], 2),
             m_round32=f(u["logit_rounding"]["fp32"], 3), m_round16=f(u["logit_rounding"]["fp16"], 3), m_roundrc=f(u["logit_rounding"]["fp16_recentred"], 3),
             m_round_cost=f(u["logit_rounding"]["fp16"] - u["logit_rounding"]["fp32"], 3), m_spacing=f(u["logit_rounding"]["median_fp16_spacing_at_top_logit"], 1),
             m_round_windows=f"{u['logit_rounding']['windows']:,}",
             m_late_zero_pct=pct(u["logit_probes"][-1]["zero_frac"], 0),
             m_head_logit_last=f(hd["logit_probes"][-1]["logit_mean"], 1), m_sc_logit_last=f(sc_["logit_probes"][-1]["logit_mean"], 2),
             m_unsc_logit_last=f(u["logit_probes"][-1]["logit_mean"], 0))
    D.pop("r2")   # numbers only; the figures do not use it

if "batch" in D and "speed" in D:   # round 4: checkpointing's time, and MFU with causal attention counted once
    t0, t1 = D["batch"]["time"][0]["step_s"], D["batch"]["time"][1]["step_s"]
    N["ck_extra_pct"] = pct(t1 / t0 - 1, 0); N["ck_extra_ms"] = f((t1 - t0) * 1000, 0)
    N["ck_t0_ms"] = f(t0 * 1000, 0); N["ck_rest_ms"] = f((2 * t0 - t1) * 1000, 0)
    SH = D["ledger"]["shapes"]; FL = D["speed"]["flops_per_step"]
    for sz in ["wren", "robin", "heron"]:
        r = next(r for r in D["speed"]["rows"] if r["size"] == sz and r["prec"] == "bf16" and not r["compile"] and r["fused"] and not r["tf32"])
        half = 6 * 64 * 256 * 12 * SH[sz]["layers"] * 256 * SH[sz]["d"] / 6 / 2   # half of attention's 12 L T d per token, over the batch
        N[f"mfu_{sz}_half"] = pct((FL[sz] - half) / r["step_s"] / 209.5e12, 0)

if "speed" in D:   # round 5: heron's tokens a second with TF32 and with plain fp32
    for tf, nm in [(True, "tf32"), (False, "fp32")]:
        r = next(r for r in D["speed"]["rows"] if r["size"] == "heron" and r["prec"] == "fp32" and r["tf32"] == tf and not r["compile"] and r["fused"])
        N[f"sp_heron_{nm}_toks"] = f"{round(r['tok_per_s'], -3):,.0f}"

R6 = O("r6"); P6, K6 = R6["plain"], R6["ckpt"]   # final polish: heron's step timed piece by piece
N["t_fwd_ms"] = f(P6["fwd_blocks_ms"], 1); N["t_bwd_ms"] = f(P6["bwd_blocks_ms"], 1)
N["t_ratio"] = f(P6["bwd_blocks_ms"] / P6["fwd_blocks_ms"], 1); N["t_step_ms"] = f(P6["step_ms"], 0)
N["t_bwd_ck_ms"] = f(K6["bwd_blocks_ms"], 1); N["t_recomp_ms"] = f(K6["bwd_blocks_ms"] - P6["bwd_blocks_ms"], 1)
N["t_recomp_pct"] = pct((K6["bwd_blocks_ms"] - P6["bwd_blocks_ms"]) / P6["fwd_blocks_ms"], 0)
N["t_step_ck_ms"] = f(K6["step_ms"], 0); N["t_ck_extra_pct"] = pct(K6["step_ms"] / P6["step_ms"] - 1, 0)
N["t_rest_ms"] = f(P6["embed_ms"] + P6["fwd_head_ms"] + P6["bwd_head_ms"] + P6["bwd_embed_ms"], 1); N["t_opt_ms"] = f(P6["opt_ms"], 1)

# rounds 4 and 5: the output layer's rows and the hidden states after the unscaled and the scaled fp16 runs (r4.json, r5.json)
R4 = O("r4"); U, S = R4["fp16"], R4["fp16scaled"]
N["r4_norm_u"] = f(U["row_norm_mean"], 1); N["r4_norm_s"] = f(S["row_norm_mean"], 1)
N["r4_share_u"] = pct(U["mean_row_norm_share"], 0); N["r4_share_s"] = pct(S["mean_row_norm_share"], 0)
N["r4_corr_u"] = f(U["corr_logfreq_meanlogit"], 2); N["r4_corr_s"] = f(S["corr_logfreq_meanlogit"], 2)
N["r4_rowfreq_u"] = f(U["corr_logfreq_rownorm"], 2)
R5 = O("r5"); U5, S5 = R5["fp16"], R5["fp16scaled"]
N["r5_hshare_u"] = pct(U5["h_mean_share"], 0); N["r5_hshare_s"] = pct(S5["h_mean_share"], 0)
N["r5_cos_u"] = f(U5["cos_rowmean_hmean"], 3); N["r5_cos_s"] = f(S5["cos_rowmean_hmean"], 2)
N["r5_aside"] = ("What we measured after the two fp16 runs, unscaled against scaled: the rows' mean length is "
    f"{N['r4_norm_u']} against {N['r4_norm_s']}; the length of the rows' mean vector is {N['r4_share_u']} of a row's mean "
    f"length, against {N['r4_share_s']} (100% would mean every row the same), so the unscaled rows share one direction; "
    f"the hidden states' mean vector is {N['r5_hshare_u']} of their mean length, against {N['r5_hshare_s']}, and the rows' "
    f"mean points along it (cosine similarity, the cosine of the angle between two vectors, 1 for the same direction: "
    f"{N['r5_cos_u']}, against {N['r5_cos_s']}); a row's length barely follows its word's frequency (correlation "
    f"{N['r4_rowfreq_u']} unscaled). What these do not show is the cause of the loss: a part shared by every row adds the "
    "same amount to every word's logit at a position, which the softmax ignores, so the shared direction alone does not "
    "raise the loss. Our reading is that the rows grow along what the hidden states have in common because nothing pushes "
    "them apart; how the frequency order is lost is not established.")

# ------------------------------------------------------------------------------------------------ write
s = "// written by src/make_data.py from src/out/*.json; do not edit by hand\nwindow.PMD=" + json.dumps(rnd(D), separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "parts", "22_js_pm_0data.js"), "w").write(s)
json.dump(N, open(os.path.join(HERE, "out", "page_numbers.json"), "w"), indent=0, ensure_ascii=False)
print("PMD", len(s), "bytes;", len(N), "page numbers")

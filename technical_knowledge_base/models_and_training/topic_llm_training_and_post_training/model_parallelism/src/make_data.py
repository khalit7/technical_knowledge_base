#!/usr/bin/env python3
"""make_data.py: writes parts/22_js_mp_0data.js (window.MPD, the figures' data) and out/prose.json (the measured
numbers the Reading tab's prose quotes as @@KEY@@, filled in by build.sh) from out/*.json. Run by build.sh; do not
edit the outputs by hand."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
O = lambda n: json.load(open(os.path.join(HERE, "out", n)))
counts, tp, ring, sim = O("counts.json"), O("tp.json"), O("ring.json"), O("pipe_sim.json")
# MP_PP_PREVIEW: a layout-only preview with a stand-in file before out/pp.json exists; never used for the published page
pp = json.load(open(os.environ["MP_PP_PREVIEW"])) if os.environ.get("MP_PP_PREVIEW") else O("pp.json")

r0, r1 = pp["ranks"][0], pp["ranks"][1]
sweep = {}
for k in r0["sweep"]:
    a, b = r0["sweep"][k], r1["sweep"][k]
    sweep[k] = dict(sched=a["sched"], m=a["m"], idle0=round(a["idle_share"], 4), idle1=round(b["idle_share"], 4),
                    wall_ms=round(max(a["wall_ms"], b["wall_ms"]), 2), mem0=round(a["peak_above_weights_GB"], 3),
                    mem1=round(b["peak_above_weights_GB"], 3), held0=a["peak_inflight"], formula=round(a["formula_idle"], 4))
one = {k: round(v["wall_ms"], 2) for k, v in r0["one_gpu"].items()}
eq = {s: dict(grad=max(r0["equality"][s]["grad_rel_err_max"], r1["equality"][s]["grad_rel_err_max"]),
              emb=max(r0["equality"][s]["emb_grad_rel_err"], r1["equality"][s]["emb_grad_rel_err"]),
              loss_pp=r1["equality"][s]["loss_pipeline"], loss_one=r0["equality"][s]["loss_one_gpu"]) for s in ("gpipe", "1f1b")}

t0 = tp["ranks"][0]
D = dict(
    counts=dict(robin=counts["robin"], llama={k: counts["llama"][k] for k in ("seqs_per_step", "gpus", "gpus_per_seq", "act_seq_GB", "tokens_per_step", "layer_inputs_seq_GB")},
                mesh=counts["llama"]["mesh"], layout={k: dict(comm=v["comm"], t=v["t"], t_comp=v["t_comp"]) for k, v in counts["layout"].items() if "comm" in v}),
    tp=dict(loss_one=t0["fp32"]["loss_one_gpu"], loss_tp=t0["fp32"]["loss_tp"], ar_fwd=t0["fp32"]["allreduce_fwd"], ar_bwd=t0["fp32"]["allreduce_bwd"],
            numel=t0["fp32"]["allreduce_numel"][0], row_first=t0["row_first"]["rel_err"],
            ms_one=t0["timing_bf16"]["step_one_gpu_ms"], ms_tp=t0["timing_bf16"]["step_tp2_ms"], ms_comm=t0["timing_bf16"]["comm_ms_per_step"]),
    pp=dict(sweep=sweep, one=one, eq=eq),
    ring={k: dict(pairs_balanced=v["pairs_balanced"], pairs_halves=v["pairs_halves"], err=v["max_abs_err"]) for k, v in ring.items() if k != "window"},
    sim=[{k: c[k] for k in ("p", "m", "v", "sched", "idle_share", "peak_held")} for c in sim["cases"]],
)
src = "// written by src/make_data.py from src/out/*.json; do not edit by hand\nwindow.MPD=" + json.dumps(D, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "parts", "22_js_mp_0data.js"), "w").write(src)

# ---- the measured numbers quoted in the prose
pc = lambda x: f"{100 * x:.0f}%"
def gb(x): return f"{x:.2f} GB" if x < 10 else f"{x:.1f} GB"
ms = [1, 2, 4, 8, 16]
idle_g = [sweep[f"gpipe_m{m}"] for m in ms]
idle_f = [sweep[f"1f1b_m{m}"] for m in ms]
f16 = sweep["1f1b_m16"]
busy = {k: (round(r0["sweep"][k]["busy_ms"]), round(r1["sweep"][k]["busy_ms"])) for k in r0["sweep"]}
sent = ("GPU 1 was idle " + ", ".join(pc(s["idle1"]) for s in idle_f) +
        " for " + ", ".join(str(m) for m in ms) + " micro-batches, close to the formula's " + ", ".join(pc(1 / (m + 1)) for m in ms) +
        ". GPU 0 did not follow the formula: it was idle more, " + pc(idle_f[0]["idle0"]) + " falling to " + pc(idle_f[-1]["idle0"]) +
        ", for a reason the formula assumes away: the stages are not equal. Stage 2 also runs the output layer and the loss, so at 16 micro-batches it computed for "
        + str(busy["1f1b_m16"][1]) + " ms of the " + f"{f16['wall_ms']:.0f}" + "-ms step against stage 1's " + str(busy["1f1b_m16"][0]) +
        " ms, and GPU 0 waited for it; Llama 3 lists the same computation imbalance as a problem of pipelines (section 3.3.2). Every number is in the {{Advanced tab, A8|#t-adv}}.")
prose = {
    "PP_EQ": f"{max(eq['gpipe']['grad'], eq['1f1b']['grad'], eq['gpipe']['emb'], eq['1f1b']['emb']):.0e}".replace("e-0", " × 10<sup>−").replace("e-", " × 10<sup>−") + "</sup>",
    "PP_IDLE_SENT": sent,
    "PP_ONE": f"{sweep['1f1b_m1']['wall_ms']:.0f} ms a step on two GPUs against {one['m1']:.0f} ms on one, for one micro-batch of 32 windows; with 16 micro-batches, {sweep['1f1b_m16']['wall_ms']:.0f} ms against {one['m16']:.0f} ms",
    "PP_MEM_G16": gb(sweep["gpipe_m16"]["mem0"]),
    "PP_MEM_F16": gb(sweep["1f1b_m16"]["mem0"]),
    "PP_MEM_G_SERIES": ", ".join(f"{sweep[f'gpipe_m{m}']['mem0']:.2f}" for m in ms) + " GB",
    "PP_MEM_F_MAX": gb(max(sweep[f"1f1b_m{m}"]["mem0"] for m in ms)),
    "PP_IDLE1_G16": pc(sweep["gpipe_m16"]["idle1"]), "PP_IDLE1_F16": pc(sweep["1f1b_m16"]["idle1"]),
}
_ll = counts["llama"]
prose["RC_FIT"] = f"{_ll['recompute_fit_GB']:.0f} GB"
prose["RC_LW"] = f"{_ll['layer_weights_bf16_GB']:.1f} GB"
prose["RC_FIT_LW"] = f"{_ll['recompute_fit_with_layer_weights_GB']:.0f} GB"
prose["ML_GRADW"] = f"{_ll['mem_ledger']['fp32_grad_whole_GB']:.1f} GB"
prose["ML_TOT_GRADW"] = f"{_ll['mem_ledger']['total_if_grad_whole_GB']:.0f} GB"
prose["CP_MB"] = f"{_ll['cp']['cp_bytes_gpu_layer_MB']:.0f} MB"
prose["TP_MB"] = f"{_ll['cp']['tp_bytes_gpu_layer_MB']:,.0f} MB"
prose["TP_OVER_CP"] = f"{_ll['cp']['tp_over_cp']:.0f}"
prose["P8_ACT"] = f"{_ll['mem_ledger_pp8']['act_GB']:.1f} GB"
prose["P8_W"] = f"{_ll['mem_ledger_pp8']['weights_bf16_GB']:.1f} GB"
prose["P8_TOT"] = f"{_ll['mem_ledger_pp8']['total_GB']:.0f} GB"
prose["TP8_WB"] = f"{_ll['weights_per_gpu_tp8_B']:.1f} billion"
prose["TP8_WGB"] = f"{_ll['weights_bf16_per_gpu_tp8_GB']:.0f} GB"
prose["RC_FIT_G16"] = f"{_ll['recompute_fit_with_layer_grad16_GB']:.0f} GB"
prose["RC_FIT_G32"] = f"{_ll['recompute_fit_with_layer_grad32_GB']:.0f} GB"
prose["PP_MEM_F2"] = gb(sweep["1f1b_m2"]["mem0"])
rows = "".join(f"<tr><td>{m}</td>" + "".join(f"<td>{sweep[f'{sc}_m{m}']['wall_ms']:.1f}</td><td>{pc(sweep[f'{sc}_m{m}']['idle0'])} / {pc(sweep[f'{sc}_m{m}']['idle1'])}</td><td>{sweep[f'{sc}_m{m}']['mem0']:.2f}</td>" for sc in ("gpipe", "1f1b")) + f"<td>{pc(1 / (m + 1))}</td><td>{one[f'm{m}']:.1f}</td></tr>" for m in ms)
prose["PP_TABLE"] = ('<div class="tw"><table class="dl-t"><tr><th rowspan="2">m</th><th colspan="3">GPipe</th><th colspan="3">1F1B</th><th rowspan="2">formula idle</th><th rowspan="2">one GPU, ms</th></tr>'
    '<tr><th>ms</th><th>idle GPU 0 / 1</th><th>GB above weights, GPU 0</th><th>ms</th><th>idle GPU 0 / 1</th><th>GB above weights, GPU 0</th></tr>' + rows + '</table></div>'
    f'<p>Equality (32-bit, 4 micro-batches of 4 windows): the pipeline\'s loss {eq["1f1b"]["loss_pp"]:.7f} against {eq["1f1b"]["loss_one"]:.7f} accumulated on one GPU; '
    f'largest gradient error relative to its size {max(eq["gpipe"]["grad"], eq["1f1b"]["grad"]):.1e}, tied embedding {max(eq["gpipe"]["emb"], eq["1f1b"]["emb"]):.1e}. '
    'Idle share is 1 minus the GPU\'s computing time (CUDA events around every forward and backward) over the step\'s time; memory is the peak above the stage\'s weights at the start of the step (activations, gradients and buffers); medians of 5 steps after 2 warm-ups.</p>')
json.dump(prose, open(os.path.join(HERE, "out", "prose.json"), "w"), indent=1, ensure_ascii=False)
print("MPD", len(src), "bytes; prose", list(prose))

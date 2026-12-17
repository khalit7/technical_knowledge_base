#!/usr/bin/env python3
"""make_data.py: the page's data and prose numbers, from the runs' outputs (lesson 5).

Reads out/{equal,coll,speed,overlap,zero,big,resume}.json (written by dp_runs.py) and the world's numbers.json;
writes parts/22_js_dp_0data.js (window.DPD, the figures' data) and out/prose.json (every @@KEY@@ in the parts).
Stdlib only; numbers are formatted with exact decimals (half-up), so a rebuild never changes the page.
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
J = lambda n: json.load(open(os.path.join(OUT, n + ".json")))
W = json.load(open(os.path.join(HERE, "../../src/world/numbers.json")))


def r(x, nd=0):
    q = Decimal(1).scaleb(-nd)
    return Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)


def f(x, nd=0, comma=True):
    if nd < 0:                                   # round to tens, hundreds, thousands ... and print as an integer
        v = int(r(float(x) / 10 ** -nd, 0)) * 10 ** -nd
        return f"{v:,}"
    v = r(x, nd)
    s = f"{v:,}" if comma else str(v)
    return s


eq, co, sp, ov, ze, bg, rs, o32, tl = (J(n) for n in ("equal", "coll", "speed", "overlap", "zero", "big", "resume", "overlap32", "timeline"))
P = {}
GB = 1e9

# ---- section 1: DDP equals gradient accumulation (robin, 1,000 steps)
c = eq["compare"]
P["EQ_STEPS"] = f(eq["steps"])
P["EQ_HELDOUT"] = f(eq["one_gpu_2x32"]["heldout_512"], 4)
P["EQ_HELDOUT_1X64"] = f(eq["one_gpu_1x64"]["heldout_512"], 4)
P["EQ_HELDOUT_4X16"] = f(eq["one_gpu_4x16"]["heldout_512"], 4)
P["EQ_HELDOUT_2X2X16"] = f(eq["ddp_2x2x16"]["heldout_512"], 4)
P["EQ_LOSS_END"] = f(eq["one_gpu_2x32"]["loss"][-1], 4)
assert c["one_gpu_2x32_vs_ddp_2x32"]["identical_losses"] and c["one_gpu_2x32_vs_ddp_2x32"]["weights_identical"]
assert eq["ddp_2x32"]["ranks_identical"] and eq["ddp_2x2x16"]["ranks_identical"]
x = c["one_gpu_4x16_vs_ddp_2x2x16"]
P["EQ4_FIRST_STEP"] = str(x["first_step_differing"] + 1)
d4 = [a - b for a, b in zip(eq["one_gpu_4x16"]["loss"], eq["ddp_2x2x16"]["loss"])]
P["EQ4_FIRST_DIFF"] = "{:.1e}".format(abs(d4[x["first_step_differing"]])).replace("e-0", " × 10<sup>−").replace("e-", " × 10<sup>−") + "</sup>"
P["EQ4_MAXSTEP"] = f(x["max_abs_loss_diff"], 3)
m100 = lambda l: [sum(l[i:i + 100]) / 100 for i in range(0, len(l), 100)]
d100 = max(abs(a - b) for a, b in zip(m100(eq["one_gpu_4x16"]["loss"]), m100(eq["ddp_2x2x16"]["loss"])))
P["EQ4_MAX100"] = f(d100, 4)
x2 = c["one_gpu_1x64_vs_one_gpu_2x32"]
d100b = max(abs(a - b) for a, b in zip(m100(eq["one_gpu_1x64"]["loss"]), m100(eq["one_gpu_2x32"]["loss"])))
P["EQ1_MAX100"] = f(d100b, 4)
P["EQ1_MAXSTEP"] = f(x2["max_abs_loss_diff"], 3)
P["EQ_WALL_1"] = f(eq["one_gpu_2x32"]["wall_s"], 1)
P["EQ_WALL_DDP"] = f(eq["ddp_2x32"]["wall_s"], 1)
rb = eq["vs_robin_base_log"]
assert all(abs(a["robin_base"] - a["here"]) < 5e-6 for a in rb)

# ---- section 2: the collectives
sz = {row["bytes"]: row for row in co["sizes"]}
rob = sz[27_435_520 * 4]
her = sz[205_882_368 * 4]
P["ROBIN_GRAD_MB"] = f(27_435_520 * 4 / 1e6, 1)
P["HERON_GRAD_MB"] = f(205_882_368 * 4 / 1e6, 0)
P["AR_ROBIN_MS"] = f(rob["all_reduce_ms"], 2)
co_ar_robin = rob["all_reduce_ms"]
P["RS_ROBIN_MS"] = f(rob["reduce_scatter_ms"], 2)
P["AG_ROBIN_MS"] = f(rob["all_gather_ms"], 2)
P["RSAG_ROBIN_MS"] = f(rob["rs_then_ag_ms"], 2)
P["AR_HERON_MS"] = f(her["all_reduce_ms"], 1)
P["BUSBW_ROBIN"] = f(rob["busbw_GBs_all_reduce"], 2)
big = [row for row in co["sizes"] if row["bytes"] >= 8 * 2**20]
P["BUSBW_LO"] = f(min(row["busbw_GBs_all_reduce"] for row in big), 1)
P["BUSBW_HI"] = f(max(row["busbw_GBs_all_reduce"] for row in big), 1)
small = sz[2**20]
P["BUSBW_1MB"] = f(small["busbw_GBs_all_reduce"], 1)
P["AR_1MB_US"] = f(small["all_reduce_ms"] * 1000, 0)
P["HERON_N"] = f(W["ladder"]["heron"]["params"], 0)
RB = W["robin_base"]
P["RB_WALL_S"] = f(RB["rough_wall_s"], 0)
P["RB_STEPS"] = f(RB["steps"], 0)
# Llama 3.1 405B's 3.8e25 training FLOPs (Llama Team 2024) at robin-base's one-GPU rate (world: FLOPs / wall time), in years
P["L405_YEARS"] = f(3.8e25 / (RB["approx_train_flops"] / RB["rough_wall_s"]) / (365.25 * 86400), -3)
P["NV_X"] = f(450 / rob["busbw_GBs_all_reduce"], 0)
P["SENDRECV"] = f(co["sendrecv_256MiB_GBs"], 0)
P["AR_1GB_MS"] = f(sz[2**30]["all_reduce_ms"], 0)

# ---- section 3: overlap and speed
for size, key in (("robin", "R"), ("heron", "H")):
    s1 = sp[size]["one_gpu"]
    dd = sp[size]["ddp"]
    o = ov[size]
    b = sp[size]["batch_per_gpu"]
    P[f"{key}_B"] = str(b)
    P[f"{key}_ONE_MS"] = f(s1["step_ms"], 1)
    P[f"{key}_ONE_TPS"] = f(s1["tok_per_s"], -3)
    P[f"{key}_FWD_MS"] = f(s1["forward_ms"], 1)
    P[f"{key}_BWD_MS"] = f(s1["backward_ms"], 1)
    P[f"{key}_DDP_MS"] = f(o["ddp"]["step_ms"], 1)
    P[f"{key}_HAND_MS"] = f(o["hand"]["step_ms"], 1)
    P[f"{key}_EAGER_MS"] = f(o["ddp_eager_hook"]["step_ms"], 1)
    P[f"{key}_NOCOMM_MS"] = f(o["ddp_no_comm"]["step_ms"], 1)
    P[f"{key}_DDP_TPS"] = f(2 * b * 256 / o["ddp"]["step_ms"] * 1000, -3)
    P[f"{key}_HAND_TPS"] = f(2 * b * 256 / o["hand"]["step_ms"] * 1000, -3)
    P[f"{key}_DDP_EFF"] = f(100 * (2 * b * 256 / o["ddp"]["step_ms"] * 1000) / (2 * s1["tok_per_s"]), 0)
    P[f"{key}_HAND_EFF"] = f(100 * (2 * b * 256 / o["hand"]["step_ms"] * 1000) / (2 * s1["tok_per_s"]), 0)
    P[f"{key}_DDP_KERN"] = str(o["ddp"]["profile"]["compute_kernels_started_during_allreduce"])
    P[f"{key}_HAND_KERN"] = str(o["hand"]["profile"]["compute_kernels_started_during_allreduce"])
    P[f"{key}_KERN"] = str(o["hand"]["profile"]["compute_kernels"])
    P[f"{key}_AR_KERN_DDP"] = str(o["ddp"]["profile"]["allreduce_kernels"])
    P[f"{key}_AR_KERN_HAND"] = str(o["hand"]["profile"]["allreduce_kernels"])
    P[f"{key}_AR_MS"] = f(dd["allreduce_all_grads_ms"], 1)
    caps = {k: v for k, v in dd.items() if k.startswith("cap") and k.endswith("same_per_gpu")}
    P[f"{key}_CAP_MIN"] = f(min(v["step_ms"] for v in caps.values()), 1)
    P[f"{key}_CAP_MAX"] = f(max(v["step_ms"] for v in caps.values()), 1)
    P[f"{key}_SAMEG_MS"] = f(dd["cap25_same_global"]["step_ms"], 1)
    P[f"{key}_SAMEG_GAIN"] = f(100 * (s1["step_ms"] / dd["cap25_same_global"]["step_ms"] - 1), 0)
    P[f"{key}_HALF_MS"] = f(sp[size]["one_gpu_half"]["step_ms"], 1)
P["PLAIN_MM"] = f(ov["plain"]["matmuls_ms"], 1)
P["PLAIN_AR"] = f(ov["plain"]["allreduce_ms"], 1)
P["PLAIN_BOTH"] = f(ov["plain"]["both_ms"], 1)


# section 3's table and timeline: one job (out/timeline.json), one one-GPU reference for every robin row
def _row(key, ms, tokens_per_step, one_tps):
    tps = tokens_per_step / ms * 1000
    P[key + "_MS"] = f(ms, 1); P[key + "_TPS"] = f(tps, -3); P[key + "_EFF"] = f(100 * tps / (2 * one_tps), 0)
    P[key + "_GAIN"] = f(100 * (tps / one_tps - 1), 0)
    return tps
_o64, _o32 = tl["one_gpu_64"], tl["one_gpu_32"]
_t1 = 64 * 256 / _o64["step"] * 1000
P["T_ONE_MS"] = f(_o64["step"], 1); P["T_ONE_TPS"] = f(_t1, -3)
P["T_ONE_FWD"] = f(_o64["fwd"], 1); P["T_ONE_BWD"] = f(_o64["bwd"] - _o64["fwd"], 1)
for _k, _m, _b in (("T_DDP32", "ddp_32", 32), ("T_HAND32", "hand_32", 32), ("T_DDP64", "ddp_64", 64), ("T_HAND64", "hand_64", 64)):
    _row(_k, tl[_m]["step"], 2 * _b * 256, _t1)
    P[_k + "_KERN"] = str(tl[_m]["profile"]["compute_kernels_started_during_allreduce"])
P["T_KERN"] = str(tl["hand_32"]["profile"]["compute_kernels"])
P["T_DDP32_CUT"] = f(100 * (1 - tl["ddp_32"]["step"] / _o64["step"]), 0)
P["T_HAND32_CUT"] = f(100 * (1 - tl["hand_32"]["step"] / _o64["step"]), 0)
# the parts of a two-GPU step's arithmetic: one GPU on 32 windows
P["T_FWD32"] = f(_o32["fwd"], 2); P["T_BWD32_MS"] = f(_o32["bwd"] - _o32["fwd"], 2); P["T_OPT32"] = f(_o32["step"] - _o32["bwd"], 2)
P["T_AR"] = f(tl["allreduce_alone_ms"], 2)
_ideal = _o32["fwd"] + max(_o32["bwd"] - _o32["fwd"], tl["allreduce_alone_ms"]) + (_o32["step"] - _o32["bwd"])
P["T_IDEAL"] = f(_ideal, 1); P["T_IDEAL_GAIN"] = f(100 * (_o64["step"] / _ideal - 1), 0)
P["T_IDEAL_CUT"] = f(100 * (1 - _ideal / _o64["step"]), 0)
P["T_IDEAL_EFF"] = f(100 * _o64["step"] / (2 * _ideal), 0)
_h = tl["hand_32"]
P["T_H_FIRST"] = f(_h["first"] - _h["fwd"], 1)            # first gradient ready, after backward began
P["T_H_BWD"] = f(_h["bwd"] - _h["fwd"], 1)                  # backward with the sending beside it
P["T_H_TAIL"] = f(_h["comm"] - _h["bwd"], 1)                # all-reduce still running after backward
P["T_H_ARSPAN"] = f(_h["comm"] - _h["first"], 1)
P["T_H_OVER"] = f(_h["step"] - _ideal, 1)
P["T_H_SLOW"] = f((_h["comm"] - _h["first"]) - tl["allreduce_alone_ms"], 1)     # sending beside backward, slower than alone
P["T_H_LATE"] = f(_h["first"] - _h["fwd"], 1)
P["T_H_LATE2"] = f(_h["first"] - _h["fwd"], 2); P["T_H_ARSPAN2"] = f(_h["comm"] - _h["first"], 2)
P["T_H_BWD2"] = f(_h["bwd"] - _h["fwd"], 2); P["T_H_TAIL2"] = f(_h["comm"] - _h["bwd"], 2)
P["T_AR_EXCESS"] = f(tl["allreduce_alone_ms"] - (_o32["bwd"] - _o32["fwd"]), 1)
P["T_IDEAL_C"] = f(_o32["fwd"] + max(_o32["bwd"] - _o32["fwd"], co_ar_robin) + (_o32["step"] - _o32["bwd"]), 1)
P["T_IDEAL_C_GAIN"] = f(100 * (_o64["step"] / (_o32["fwd"] + max(_o32["bwd"] - _o32["fwd"], co_ar_robin) + (_o32["step"] - _o32["bwd"])) - 1), 0)
_d = tl["ddp_32"]
P["T_D_AFTER"] = f(_d["bwd"] - _d["fwd"] - (_o32["bwd"] - _o32["fwd"]), 1)   # DDP's backward-plus-send minus backward alone

# ---- section 4 and 5: ZeRO and FSDP on heron
Nh = 205_882_368

# the peak, accounted (section 4's table): what each GPU holds when forward starts (after zero_grad),
# what forward adds (activations), and the peak just after
for _m, _k in (("ddp_view", "PK_DDP"), ("zero1", "PK_Z1"), ("zero2", "PK_Z2"), ("fsdp", "PK_Z3")):
    _b = ze[_m]["mem_bytes"]
    P[_k + "_HELD"] = f(_b["after_zero_grad"] / GB, 2)
    P[_k + "_ACT"] = f((_b["after_forward"] - _b["after_zero_grad"]) / GB, 2)
    P[_k + "_AF"] = f(_b["after_forward"] / GB, 2)
    P[_k + "_PEAK"] = f(_b["peak_step"] / GB, 2)
P["PK_DDP_EXTRA"] = f((ze["ddp_view"]["mem_bytes"]["after_zero_grad"] - ze["zero1"]["mem_bytes"]["after_zero_grad"]) / GB, 2)
P["PK_ABOVE_MAX"] = f(max(ze[m]["mem_bytes"]["peak_step"] - ze[m]["mem_bytes"]["after_forward"] for m in ("ddp_view", "zero1", "zero2", "fsdp")) / GB, 2)
for mode, key in (("ddp", "DDP0"), ("ddp_view", "DDP"), ("zero1", "Z1"), ("zero2", "Z2"), ("fsdp", "Z3"), ("fsdp_noreshard", "NR")):
    m = ze[mode]["mem_bytes"]
    P[f"{key}_STATES"] = f(m["after_step"] / GB, 2)
    P[f"{key}_BPW"] = f(m["after_step"] / Nh, 0)
    P[f"{key}_PEAK"] = f(m["peak_step"] / GB, 2)
    P[f"{key}_MS"] = f(ze[mode]["step_ms_median_after_2"], 0)
    P[f"{key}_REST"] = f(m["after_zero_grad"] / GB, 2)
P["Z_B"] = str(ze["ddp"]["batch_per_rank"])
P["Z_STEPS"] = str(len(ze["ddp"]["losses"]))
lz = lambda mode: [sum(x) / 2 for x in ze[mode]["losses"]]
P["Z12_MAXDIFF"] = "{:.0e}".format(max(abs(a - b) for a, b in zip(lz("zero1"), lz("ddp")))).replace("e-0", " × 10<sup>−") + "</sup>"
assert lz("fsdp") == lz("ddp") and lz("fsdp_noreshard") == lz("ddp")
for k, bpw in (("L16", 16), ("L12", 12), ("L10", 10), ("L8", 8), ("L20", 20)):
    P[k] = f(bpw * Nh / GB, 2)
# the 2.3B model
Nb = bg["one_gpu"]["params"]
P["BIG_N"] = f(Nb / 1e9, 2)
P["BIG_N_FULL"] = f(Nb)
P["BIG_STATES"] = f(16 * Nb / GB, 1)
P["BIG_W"] = f(4 * Nb / GB, 1)
P["BIG_OOM_AT"] = f(bg["one_gpu"]["allocated_at_oom_GB"], 1)
P["BIG_AFTER_BWD"] = f(bg["one_gpu"]["after_backward_GB"], 1)
P["GPU_GB"] = f(bg["one_gpu"]["gpu_total_GB"], 1)
fb = bg["fsdp_two_gpus"]
P["BIG_FSDP_STATES"] = f(fb["after_step_GB"], 1)
P["BIG_FSDP_PEAK"] = f(fb["peak_GB"], 1)
P["BIG_FSDP_S"] = f(fb["step_s_median"], 2)
bl = [sum(x) / 2 for x in fb["losses"]]
P["BIG_L0"] = f(bl[0], 2)
P["BIG_L1"] = f(bl[1], 1)
P["BIG_L7"] = f(bl[6], 2)
P["BIG_L8"] = f(bl[7], 2)
# the CPU control without sharding (spike_cpu.py, out/spike_cpu.txt): loss before and after Adam's first update
import re as _re
_sp = {}
for _l in open(os.path.join(OUT, "spike_cpu.txt")):
    _m = _re.match(r"d=(\d+) L=(\d+) step (\d+) lr \S+ loss ([\d.]+) gradnorm \S+\s+same-batch loss after update ([\d.]+)", _l)
    if _m:
        _sp[(int(_m[1]), int(_m[3]))] = (float(_m[4]), float(_m[5]))
P["SPK_W_BEFORE"] = f(_sp[(3072, 1)][0], 2)
P["SPK_W_AFTER"] = f(_sp[(3072, 1)][1], 1)
P["SPK_W7"] = f(_sp[(3072, 7)][0], 2)
P["SPK_W8"] = f(_sp[(3072, 8)][0], 2)
P["SPK_N_1"] = f(_sp[(1024, 1)][0], 2)
P["SPK_N_2"] = f(_sp[(1024, 2)][0], 2)
P["SPK_N_3"] = f(_sp[(1024, 3)][0], 2)
P["BIG_LEND"] = f(bl[-1], 2)
P["BIG_STEPS"] = str(len(bl))
P["BIG_SHARD_GB"] = f(fb["after_shard_GB"], 2)
# forward holds weights, m and v: the after-step reading less the sharded gradients (same size as the weight shard), freed by zero_grad
_fwd_held = fb["after_step_GB"] - fb["after_shard_GB"]
P["BIG_FWD_HELD"] = f(_fwd_held, 1); P["BIG_PEAK_ABOVE"] = f(fb["peak_GB"] - _fwd_held, 0)
_ba = json.load(open(os.path.join(OUT, "big_act.json")))
P["BIG_ACT_LAYER"] = f(_ba["per_layer_GB"], 2); P["BIG_ACT20"] = f(_ba["twenty_layers_GB"], 1)
# bytes FSDP moves per GPU per step on heron and the big model (2 GPUs: each all-gather or reduce-scatter sends half)
P["HERON_HALF_MB"] = f(4 * Nh / 2 / 1e6, 0)
P["BIG_HALF_GB"] = f(4 * Nb / 2 / GB, 2)
P["BIG_COMM_GB"] = f(3 * 4 * Nb / 2 / GB, 1)

# ---- section 6: checkpoint and resume
P["CK_SHARD0"] = f(rs["save"]["ckpt_files"]["__0_0.distcp"] / 1e6, 0)
P["CK_SHARD1"] = f(rs["save"]["ckpt_files"]["__1_0.distcp"] / 1e6, 0)
P["CK_META_KB"] = f(rs["save"]["ckpt_files"][".metadata"] / 1e3, 0)
P["CK_SAVE_S"] = f(rs["save"]["save_s"], 1)
assert rs["resume"]["vs_full"]["identical"] and rs["resume"]["weights_identical_to_full"] and rs["save"]["vs_full"]["identical"]
no = rs["resume_no_opt"]["vs_full"]["diff_at"]
P["NOOPT_152"] = f(no["152"], 2)
P["NOOPT_MAX"] = f(rs["resume_no_opt"]["vs_full"]["max_abs_diff"], 1)
P["NOOPT_300"] = f(no["300"], 2)
P["NOOPT_200"] = f(no["200"], 2)
nd = rs["resume_no_data"]["vs_full"]
P["NODATA_MAX"] = f(nd["max_abs_diff"], 2)
P["NODATA_151"] = f(nd["diff_at"]["151"], 3)
fl = {int(k): v for k, v in rs["full"]["losses"].items()}
P["FULL_150"] = f(fl[150], 3)
P["FULL_300"] = f(fl[300], 3)

# world numbers used in the prose
P["ROBIN_N"] = f(W["ladder"]["robin"]["params"]) if "ladder" in W and "robin" in W["ladder"] else "27,435,520"

for k, v in P.items():
    assert "e+" not in v.lower() and "nan" not in v.lower(), (k, v)

data = {
    "equal": {k: [round(float(sum(eq[k]["loss"][i:i + 20]) / 20), 5) for i in range(0, len(eq[k]["loss"]), 20)]
              for k in ("one_gpu_2x32", "ddp_2x32", "one_gpu_4x16", "ddp_2x2x16", "one_gpu_1x64")},
    "coll": [{"MiB": row["bytes"] / 2**20, "ar": row["all_reduce_ms"], "rs": row["reduce_scatter_ms"], "ag": row["all_gather_ms"],
              "bus": row["busbw_GBs_all_reduce"]} for row in co["sizes"] if row["bytes"] in [2**k for k in range(20, 31)]],
    "speed": {size: {"one": sp[size]["one_gpu"]["step_ms"], "ddp": ov[size]["ddp"]["step_ms"], "hand": ov[size]["hand"]["step_ms"],
                     "eager": ov[size]["ddp_eager_hook"]["step_ms"], "nocomm": ov[size]["ddp_no_comm"]["step_ms"],
                     "fwd": sp[size]["one_gpu"]["forward_ms"], "bwd": sp[size]["one_gpu"]["backward_ms"],
                     "ar": sp[size]["ddp"]["allreduce_all_grads_ms"],
                     "same": (o32["robin"]["ddp"]["step_ms"] if size == "robin" else sp[size]["ddp"]["cap25_same_global"]["step_ms"]),
                     "same_hand": (o32["robin"]["hand"]["step_ms"] if size == "robin" else None),
                     "one_same": (o32["one_gpu_64"]["step_ms"] if size == "robin" else sp[size]["one_gpu"]["step_ms"])} for size in ("robin", "heron")},
    "tl": tl,
    "zero": {mode: {"states": ze[mode]["mem_bytes"]["after_step"] / GB, "peak": ze[mode]["mem_bytes"]["peak_step"] / GB,
                    "held": ze[mode]["mem_bytes"]["after_zero_grad"] / GB,
                    "act": (ze[mode]["mem_bytes"]["after_forward"] - ze[mode]["mem_bytes"]["after_zero_grad"]) / GB,
                    "ms": ze[mode]["step_ms_median_after_2"]} for mode in ("ddp", "ddp_view", "zero1", "zero2", "fsdp", "fsdp_noreshard")},
    "N_heron": Nh,
    "big": {"N_txt": P["BIG_N_FULL"], "w_GB": bg["one_gpu"]["params"] * 4 / GB, "states_GB": bg["one_gpu"]["params"] * 16 / GB,
            "gpu_GB": bg["one_gpu"]["gpu_total_GB"]},
    "rb_wall": RB["rough_wall_s"],
    "resume": {mode: {int(k): v for k, v in rs[mode]["losses"].items()} for mode in ("full", "resume", "resume_no_opt", "resume_no_data")},
}
with open(os.path.join(HERE, "parts", "22_js_dp_0data.js"), "w") as fh:
    fh.write("// written by src/make_data.py from src/out/*.json; do not edit by hand\nwindow.DPD=" + json.dumps(data, separators=(",", ":")) + ";\n")
with open(os.path.join(OUT, "prose.json"), "w") as fh:
    json.dump(P, fh, indent=1, sort_keys=True)
print(len(P), "prose numbers")

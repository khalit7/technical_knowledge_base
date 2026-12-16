#!/usr/bin/env python3
"""counts.py: every number of lesson 6 that is counted by hand (CPU only, no model is run).

Run from src/: python3 counts.py   (writes out/counts.json; make_data.py turns it into the page's data part)

What it counts, in the order the lesson uses it:
  robin        robin's shapes (the world's ladder: width 512, 8 layers, 8 heads, MLP 2,048): what tensor parallelism
               puts on each of two GPUs, the all-reduce sizes, the pipeline's activation message, the context-parallel
               chunks and their causal work, the expert-parallel dispatch of a hypothetical 4-expert robin
  llama        Llama 3 405B (config: 126 layers, width 16,384, MLP 53,248, 128 heads, 8 key/value heads, vocabulary
               128,256; Llama 3 paper section 3.3.2 and Table 4): the opening's two walls, tensor-parallel shards,
               pipeline bubbles for its 16 stages, context-parallel chunks at 128K, the 4D layout's GPU coordinates
  layout       bytes and seconds per GPU per step on each axis of a layout (ported unchanged from the old Distributed
               Training page's src/recompute.py, whose presets it reproduces: TP 236.8 GB, DP 18.9 GB, PP 1.07 GB)
  deepseek     DeepSeek-V3's layout (technical report section 3.2): experts per GPU, nodes per token
Bytes: GB = 1e9 bytes. bf16 = 2 bytes per value. Activations: the standard estimate of about 34*s*b*h bytes per
layer for a GPT layer whose attention scores are not stored (Korthikanti et al. 2022, with FlashAttention); it is an
estimate for Llama's layer (SwiGLU MLP, grouped-query attention), not an exact count.
"""
import json, os
from fractions import Fraction

GB = 1e9
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "counts.json")
R = {}

# ------------------------------------------------------------------------------------------------ robin (the world)
d, L, H, ffn, V, T = 512, 8, 8, 2048, 4160, 256
hd = d // H
rb = dict(width=d, layers=L, heads=H, head_dim=hd, mlp=ffn, vocab=V, ctx=T)
rb["attn_mats"] = 4 * d * d                       # q, k, v, o
rb["mlp_mats"] = 2 * d * ffn                      # up (512 x 2048), down (2048 x 512)
rb["block_mats"] = rb["attn_mats"] + rb["mlp_mats"]
rb["block_params"] = rb["block_mats"] + 2 * d     # + two LayerNorm gains (no biases)
rb["up_shape"], rb["down_shape"] = [d, ffn], [ffn, d]
rb["up_half"], rb["down_half"] = [d, ffn // 2], [ffn // 2, d]
rb["up_half_n"] = d * ffn // 2                    # 524,288 weights on each GPU
rb["block_mats_per_gpu_tp2"] = rb["block_mats"] // 2
rb["heads_per_gpu_tp2"] = H // 2
# one all-reduce of a block's output for robin's training batch (64 windows x 256 tokens), bf16
B = 64
rb["batch_windows"], rb["batch_tokens"] = B, B * T
rb["allreduce_values"] = B * T * d                # 8,388,608 values
rb["allreduce_bytes_bf16"] = 2 * rb["allreduce_values"]
rb["allreduces_per_step_fwd"] = 2 * L             # two per block
rb["allreduces_per_step"] = 4 * L                 # forward and backward
# pipeline: 2 stages of 4 blocks; one micro-batch of 16 windows crossing the boundary, bf16
rb["pp_stage_layers"] = L // 2
for mb in (16, 32):
    rb[f"pp_msg_bytes_mb{mb}"] = mb * T * d * 2
# context parallelism on one 256-token window over 2 GPUs: 2 x CP = 4 chunks of 64 tokens
CP = 2
nch = 2 * CP
work = [k + 1 for k in range(nch)]                # causal: chunk k's queries see chunks 0..k (k+1 blocks of keys)
bal = {i: [i, nch - 1 - i] for i in range(CP)}    # Llama 3's assignment: rank i takes chunks i and 2CP-1-i
naive = {i: list(range(i * nch // CP, (i + 1) * nch // CP)) for i in range(CP)}
rb["cp"] = dict(CP=CP, chunks=nch, chunk_tokens=T // nch, work_per_chunk=work,
                balanced={i: dict(chunks=c, work=sum(work[k] for k in c)) for i, c in bal.items()},
                naive={i: dict(chunks=c, work=sum(work[k] for k in c)) for i, c in naive.items()},
                total_work=sum(work))
# the same with 4 GPUs: 8 chunks
nch4 = 8
w4 = [k + 1 for k in range(nch4)]
rb["cp4"] = dict(balanced=[sum(w4[k] for k in (i, nch4 - 1 - i)) for i in range(4)],
                 naive=[sum(w4[k] for k in range(2 * i, 2 * i + 2)) for i in range(4)])
# expert parallelism, hypothetical robin with 4 experts (each a copy of its MLP shape), top-1, one expert per GPU
E, tok = 4, 1024
rb["ep"] = dict(experts=E, gpus=E, tokens_per_gpu=tok, kept=tok // E, sent=tok - tok // E,
                bytes_sent_bf16=(tok - tok // E) * d * 2, alltoalls_per_moe_layer_step=4)
hot = 0.40                                          # if 40% of all tokens choose expert 0
rb["ep"]["hot_share"] = hot
rb["ep"]["hot_tokens"] = round(hot * E * tok)       # tokens expert 0's GPU must process
rb["ep"]["hot_ratio"] = round(hot * E, 2)           # against the balanced 1,024
R["robin"] = rb

# ------------------------------------------------------------------------------------------------ Llama 3 405B
def llama(L, h, f, nh, kv, V=128256, hd=128):
    attn = h * (h + 2 * kv * hd) + h * h            # q, k, v (grouped), o
    mlp = 3 * h * f                                 # SwiGLU: gate, up, down
    per_layer = attn + mlp + 2 * h
    total = 2 * V * h + L * per_layer + h           # untied input and output embeddings, final norm
    return dict(L=L, h=h, f=f, nh=nh, kv=kv, hd=hd, V=V, P=total, attn=attn, mlp=mlp, per_layer=per_layer, emb=2 * V * h)

M = {"llama3_8b": llama(32, 4096, 14336, 32, 8), "llama3_70b": llama(80, 8192, 28672, 64, 8),
     "llama3_405b": llama(126, 16384, 53248, 128, 8)}
m4 = M["llama3_405b"]
s = 8192
ll = dict(cfg=m4)
ll["P"] = m4["P"]
ll["states_16B_TB"] = 16 * m4["P"] / 1e12
ll["layer_weights_bf16_GB"] = 2 * m4["per_layer"] / GB
ll["tokens_per_step"] = 128 * 16 * 8192                         # Table 4: DP x batch/DP x sequence length
ll["seqs_per_step"] = ll["tokens_per_step"] // s
ll["gpus"] = 16384
ll["gpus_per_seq"] = ll["gpus"] // ll["seqs_per_step"]
ll["act_layer_seq_GB"] = 34 * s * m4["h"] / GB                  # one 8,192-token sequence, one layer
ll["act_seq_GB"] = ll["act_layer_seq_GB"] * m4["L"]
ll["act_seq_over_80"] = ll["act_seq_GB"] / 80
ll["layer_inputs_seq_GB"] = 2 * s * m4["h"] * m4["L"] / GB     # what full recomputation keeps (2sbh per layer)
# tensor parallelism at TP 8
ll["tp"] = dict(TP=8, heads_per_gpu=128 // 8, kv_heads_per_gpu=8 // 8, mlp_cols_per_gpu=53248 // 8,
                layer_params_per_gpu=m4["per_layer"] / 8, allreduce_msg_GB=s * m4["h"] * 2 / GB,
                ring_sent_per_allreduce_GB=2 * 7 / 8 * s * m4["h"] * 2 / GB)
# pipeline parallelism at PP 16; sequences per pipeline per step from Table 4 (batch size per DP group)
def bub(p, m, v=1):
    return dict(p=p, m=m, v=v, idle_share=(p - 1) / (v * m + p - 1), megatron=(p - 1) / (v * m))
ll["pp"] = dict(PP=16, layers_per_stage=m4["L"] / 16, msg_GB=s * m4["h"] * 2 / GB, msg_per_gpu_tp8_GB=s * m4["h"] * 2 / 8 / GB,
                stage16k=bub(16, 16), stage8k=bub(16, 32), stage16k_v2=bub(16, 16, 2), stage16k_v4=bub(16, 16, 4))
# context parallelism at 128K, CP 16 (Table 4)
S = 131072
ll["cp"] = dict(CP=16, seq=S, chunks=32, chunk_tokens=S // 32,
                rank0_chunks=[0, 31], rank5_chunks=[5, 26],
                q_bytes_layer_GB=S * m4["h"] * 2 / GB, kv_bytes_layer_GB=2 * S * m4["kv"] * m4["hd"] * 2 / GB,
                q_over_kv=(S * m4["h"]) / (2 * S * m4["kv"] * m4["hd"]),
                act_seq_GB=34 * S * m4["h"] * m4["L"] / GB)
# the 4D layout: GPU index -> coordinates, TP innermost (Llama 3 Figure 5 order [TP, CP, PP, DP])
def coords(g, TP, CP, PP, DP):
    tp = g % TP; r = g // TP
    cp = r % CP; r //= CP
    pp = r % PP; dp = r // PP
    return dict(tp=tp, cp=cp, pp=pp, dp=dp)
ll["mesh"] = dict(stage8k=dict(TP=8, CP=1, PP=16, DP=64, gpus=8 * 1 * 16 * 64),
                  stage16k=dict(TP=8, CP=1, PP=16, DP=128, gpus=8 * 1 * 16 * 128),
                  stage128k=dict(TP=8, CP=16, PP=16, DP=8, gpus=8 * 16 * 16 * 8),
                  ex_gpu=1234, ex_coords=coords(1234, 8, 1, 16, 128),
                  ex_gpu_128k=1234, ex_coords_128k=coords(1234, 8, 16, 16, 8),
                  gpus_per_pipeline=8 * 16, mfu_check=[round(430 / 989.5, 4), round(400 / 989.5, 4), round(380 / 989.5, 4)])
# one sequence's activations per GPU: an eighth (TP 8) of a sixteenth (PP 16) of the layers; 1F1B's first stage holds 16
ll["act_seq_tp8_GB"] = ll["act_seq_GB"] / 8
# without sequence parallelism, TP alone leaves the LayerNorm/dropout regions whole: sbh(10 + 24/t) per layer (Korthikanti)
ll["act_seq_tp8_nosp_GB"] = (10 + 24 / 8) * s * m4["h"] * m4["L"] / GB
# the alternative to model parallelism: full recomputation with the state sharded over every GPU
ll["states_per_gpu_16k_GB"] = 16 * m4["P"] / 16384 / GB
ll["recompute_fit_GB"] = ll["layer_inputs_seq_GB"] + ll["states_per_gpu_16k_GB"] + ll["act_layer_seq_GB"]
ll["weights_bf16_per_gpu_tp8pp16_GB"] = 2 * m4["P"] / 128 / GB
# section 6's memory ledger, first pipeline stage, 16,384-GPU stage, by the 34sbh estimate with TP 8 and sequence parallelism
_held = min(16, 16)                                              # 1F1B holds min(p, m) micro-batches; p = m = 16
ll["mem_ledger"] = dict(act_per_mb_GB=ll["act_seq_GB"] / 128, held=_held, act_GB=_held * ll["act_seq_GB"] / 128,
                        weights_bf16_GB=2 * m4["P"] / 128 / GB, state_sharded_GB=16 * m4["P"] / 128 / 128 / GB)
ll["mem_ledger"]["total_GB"] = ll["mem_ledger"]["act_GB"] + ll["mem_ledger"]["weights_bf16_GB"] + ll["mem_ledger"]["state_sharded_GB"]
# round 3: the recompute fit with one layer's weights gathered whole; the FP32 gradient accumulator if it were not sharded
ll["recompute_fit_with_layer_weights_GB"] = ll["recompute_fit_GB"] + ll["layer_weights_bf16_GB"]
ll["mem_ledger"]["fp32_grad_whole_GB"] = 4 * m4["P"] / 128 / GB
ll["mem_ledger"]["total_if_grad_whole_GB"] = ll["mem_ledger"]["total_GB"] + ll["mem_ledger"]["fp32_grad_whole_GB"]
# round 3: CP vs TP bytes per GPU per layer at 128K (TP 8, CP 16), forward plus backward
_tok = S // 16
ll["cp"]["cp_bytes_gpu_layer_MB"] = 2 * (15 / 16) * S * (2 * m4["kv"] * m4["hd"] // 8) * 2 / 1e6   # all-gather fwd + reduce-scatter bwd, KV heads split by TP
ll["cp"]["tp_bytes_gpu_layer_MB"] = 4 * (2 * 7 / 8) * _tok * m4["h"] * 2 / 1e6                     # 2 all-reduces fwd + 2 bwd
ll["cp"]["tp_over_cp"] = ll["cp"]["tp_bytes_gpu_layer_MB"] / ll["cp"]["cp_bytes_gpu_layer_MB"]
# round 3: why not PP 8 (DP 256)? the same ledger with 8 stages: m = 2048 / 256 = 8 sequences per pipeline, 1F1B holds min(p, m)
_p8 = dict(PP=8, DP=256, m=2048 // 256)
_p8["held"] = min(_p8["PP"], _p8["m"])
_p8["act_GB"] = _p8["held"] * ll["act_seq_GB"] / (8 * _p8["PP"])
_p8["weights_bf16_GB"] = 2 * m4["P"] / (8 * _p8["PP"]) / GB
_p8["state_sharded_GB"] = 16 * m4["P"] / 16384 / GB
_p8["total_GB"] = _p8["act_GB"] + _p8["weights_bf16_GB"] + _p8["state_sharded_GB"]
ll["mem_ledger_pp8"] = _p8
# final polish: TP 8 alone, each GPU holds an eighth of all 126 layers; the recompute fit with the layer's weight gradient too
ll["weights_per_gpu_tp8_B"] = m4["P"] / 8 / 1e9
ll["weights_bf16_per_gpu_tp8_GB"] = 2 * m4["P"] / 8 / GB
ll["recompute_fit_with_layer_grad16_GB"] = ll["recompute_fit_with_layer_weights_GB"] + ll["layer_weights_bf16_GB"]
ll["recompute_fit_with_layer_grad32_GB"] = ll["recompute_fit_with_layer_weights_GB"] + 2 * ll["layer_weights_bf16_GB"]
ll["cp"]["tokens_per_gpu"] = S // 16
ll["cp"]["kv_numbers_per_token_per_tp_rank"] = 2 * m4["kv"] * m4["hd"] // 8
ll["arith_at_peak_s"] = 6 * m4["P"] * ll["tokens_per_step"] / (16384 * 989.5e12)
ll["act_per_mb_per_gpu_GB"] = ll["act_seq_GB"] / 128
ll["act_first_stage_1f1b_GB"] = 16 * ll["act_seq_GB"] / 128
R["llama"] = ll
R["models"] = {k: dict(P=v["P"], L=v["L"], h=v["h"]) for k, v in M.items()}

# ------------------------------------------------------------------------------------------------ Llama 3 8B on four GPUs
# Ported unchanged from the old Distributed Training page's animation (src/recompute.py, "the animation"): one step of
# Llama 3 8B, 4 sequences of 8,192 tokens, on 4 GPUs, split one way at a time. Bytes sent per GPU per step (ring factors).
md = M["llama3_8b"]; P8 = md["P"]; n = 4; s8 = 8192; h8 = md["h"]; L8 = md["L"]; hkv8 = md["kv"] * md["hd"]
x8 = s8 * h8 * 2                                    # one sequence's hidden states, bf16
non_ffn = P8 - md["mlp"] * L8
R["l8b4"] = dict(P=P8 / GB, act_layer_GB=34 * s8 * h8 / GB, seq_acts_GB=34 * s8 * h8 * L8 / GB, x_GB=x8 / GB,
    moe_twin_P_GB=(P8 - md["mlp"] * L8 + 4 * md["mlp"] * L8) / GB,
    states_GB=dict(DP=16 * P8 / GB, TP=16 * P8 / n / GB, PP=16 * P8 / n / GB, CP=16 * P8 / GB, EP=16 * P8 / GB),
    sent_GB=dict(DP=2 * (n - 1) / n * 2 * P8 / GB, TP=4 * L8 * 2 * (n - 1) / n * (4 * x8) / GB, PP=2 * 4 * x8 / GB,
                 CP=(2 * L8 * (n - 1) / n * (4 * 2 * s8 * hkv8 * 2) + 2 * (n - 1) / n * 2 * P8) / GB,
                 EP=(4 * L8 * (n - 1) / n * x8 + 2 * (n - 1) / n * 2 * non_ffn) / GB),
    tp_allreduce_GB=4 * x8 / GB,
    ep_long_sent_GB=(2 * L8 * (n - 1) / n * (4 * x8) + 2 * (n - 1) / n * 2 * non_ffn) / GB)

# ------------------------------------------------------------------------------------------------ the layout model
# Ported unchanged from the old Distributed Training page (src/recompute.py, layout()): bytes sent per GPU per step on
# each axis with ring factors, which link each axis crosses (innermost first: TP, CP, EP, PP, DP; 8 GPUs per server),
# and the compute time at a stated MFU. Peak bandwidths, no overlap credited.
ds_total, ds_routed, ds_active = 671026419200, 653908770816, 37552282624
M["deepseek_v3"] = dict(L=61, h=7168, f=18432, nh=128, hkv=128 * 128, V=129280, P=ds_total, Pexp=ds_routed, Pact=ds_active, k=8, E=256, moeL=58)
for k in ("llama3_8b", "llama3_70b", "llama3_405b"):
    M[k].update(hkv=M[k]["kv"] * M[k]["hd"], Pexp=0, Pact=M[k]["P"], k=0, E=0, moeL=0)
RECIPES = {"zero16": dict(w=2, g=2, o=12), "llama18": dict(w=2, g=4, o=12), "ds14": dict(w=2, g=4, o=8)}
GPUS = {"h100": dict(mem=80, nv=450, ib=50, peak=989.5e12), "h800": dict(mem=80, nv=160, ib=50, peak=989.5e12)}

def layout(model, TP=1, CP=1, PP=1, DP=1, EP=1, zero=0, recipe="zero16", s=8192, b=1, m=1, gpu="h100", mfu=0.4,
           copies=1, inflight=None, disp_bytes=2, gpn=8):
    md = M[model]; r = RECIPES[recipe]; G = GPUS[gpu]
    N = TP * CP * PP * DP
    Pd = md["P"] - md["Pexp"]; Pe = md["Pexp"]
    pd = Pd / (TP * PP) * copies
    pe = Pe / (EP * PP * TP) * copies if Pe else 0.0
    Dd = DP * CP
    De = max(1, DP * CP // EP)
    Ls = md["L"] / PP
    def ar(n): return 2 * (n - 1) / n
    def rs(n): return (n - 1) / n
    def dp_bytes(p, D):
        if D <= 1 or p == 0: return 0.0
        if zero == 0: return ar(D) * r["g"] * p
        if zero in (1, 2): return rs(D) * r["g"] * p + rs(D) * 2 * p
        return rs(D) * r["g"] * p + rs(D) * 2 * p * 2 * m
    comm = {"DP": dp_bytes(pd, Dd) + dp_bytes(pe, De)}
    act_msg = s * b * md["h"] * 2 / CP
    comm["TP"] = 4 * ar(TP) * act_msg * Ls * m if TP > 1 else 0.0
    comm["CP"] = 2 * rs(CP) * (2 * s * b * md["hkv"] * 2 / TP) * Ls * m if CP > 1 else 0.0
    comm["PP"] = 2 * s * b * md["h"] * 2 / (TP * CP) * m if PP > 1 else 0.0
    if EP > 1 and md["k"]:
        Tt = s * b / (CP * TP)
        fwd = Tt * md["k"] * md["h"] * (disp_bytes + 2) * (EP - 1) / EP
        bwd = Tt * md["k"] * md["h"] * (2 + 2) * (EP - 1) / EP
        comm["EP"] = (fwd + bwd) * (md["moeL"] / PP) * m
    else:
        comm["EP"] = 0.0
    span = {"TP": TP, "CP": TP * CP, "EP": TP * CP * EP, "PP": TP * CP * EP * PP, "DP": N}
    link = {k: ("nv" if span[k] <= gpn else "ib") for k in span}
    t = {k: comm[k] / ((G["nv"] if link[k] == "nv" else G["ib"]) * GB) for k in comm}
    tokens = DP * m * b * s
    t_comp = 6 * md["Pact"] * tokens / (N * G["peak"] * mfu)
    return dict(N=N, comm={k: v / GB for k, v in comm.items()}, link=link, t=t, tokens=tokens, t_comp=t_comp)

PRESETS = {
    "l405_8k_16k": dict(model="llama3_405b", TP=8, PP=16, DP=128, zero=2, recipe="llama18", s=8192, m=16, mfu=0.41),
    "l405_8k_8k": dict(model="llama3_405b", TP=8, PP=16, DP=64, zero=2, recipe="llama18", s=8192, m=32, mfu=0.43),
    "l405_128k": dict(model="llama3_405b", TP=8, CP=16, PP=16, DP=8, zero=2, recipe="llama18", s=131072, m=16, mfu=0.38),
    "dsv3": dict(model="deepseek_v3", PP=16, DP=128, EP=64, zero=1, recipe="ds14", s=4096, m=120, gpu="h800",
                 mfu=0.3427, copies=2, inflight=17, disp_bytes=1),
}
lay = {}
for k, p in PRESETS.items():
    p = dict(p); model = p.pop("model"); p.pop("inflight", None)
    lay[k] = layout(model, **p)
l = lay["l405_8k_16k"]
lay["l405_summary"] = dict(tp_over_dp=l["comm"]["TP"] / l["comm"]["DP"], comm_t=sum(l["t"].values()),
                           comm_share=sum(l["t"].values()) / l["t_comp"], nv_over_ib=450 / 50,
                           tp_on_ib_s=l["comm"]["TP"] / 50, tp_on_ib_share=l["comm"]["TP"] / 50 / l["t_comp"])
R["layout"] = lay

# ------------------------------------------------------------------------------------------------ DeepSeek-V3
R["deepseek"] = dict(gpus=2048, PP=16, EP=64, ep_nodes=64 // 8, routed=256, active=8, shared=1,
                     experts_per_gpu=256 // 64, max_nodes_per_token=4, comm_sms=20, sms_h800=132,
                     dp=2048 // 16, nv=160, ib=50, nv_over_ib=160 / 50,
                     dsv3_ep_GB=lay["dsv3"]["comm"]["EP"], dsv3_ep_s=lay["dsv3"]["t"]["EP"], dsv3_comp_s=lay["dsv3"]["t_comp"])

# ------------------------------------------------------------------------------------------------ pipeline bubbles
def bubbles(p, m, v, F=1.0, Bk=2.0, Wt=1.0):
    ideal = m * (F + Bk)
    return {"gpipe": (p - 1) / m, "1f1b": (p - 1) / m, "interleaved": (p - 1) / (v * m),
            "zbh1": (p - 1) * (F + Bk - 2 * Wt) / ideal, "dualpipe": (p / 2 - 1) * ((F + Bk) + Bk - 3 * Wt) / ideal}
R["bubbles"] = dict(dualpipe_example=bubbles(8, 20, 2), robin_p2={m: dict(idle=1 / (m + 1), megatron=1 / m) for m in (1, 2, 4, 8, 16)},
                    fig_p4_m8=dict(idle_share=3 / 11, megatron=3 / 8), fig_p4_m1=dict(idle_share=3 / 4),
                    fig_p4_m8_v2=dict(idle_share=3 / 19, megatron=3 / 16))

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, float): return float(f"{o:.6g}")
    return o

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(clean(R), open(OUT, "w"), indent=1)
if __name__ == "__main__":
    print(json.dumps(clean({k: R[k] for k in ("llama", "layout", "deepseek")}), indent=1)[:6000])

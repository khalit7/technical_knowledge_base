"""Every derived number on the page, recomputed. Writes out/recompute.json.

check_embed.py then confirms that the page shows these numbers (and the simulator's
recorded outputs) exactly. Sources for every input are in viz_ideas.md and on the page.
Run from src/: python3 recompute.py
"""
import json, math, os

R = {}

# ---- 1. TPU peak = cores x MXUs x (side^2 MACs) x 2 FLOPs x clock -----------------------
# (generation, cores, MXUs per core, side, clock GHz or None, published peak TFLOPS, source tag)
gens = [
    ("v1", 1, 1, 256, 0.700, 92, "CACM 2020 Table 1 (8-bit TOPS)"),
    ("v2", 2, 1, 128, 0.700, 46, "CACM 2020 Table 1"),
    ("v3", 2, 2, 128, 0.940, 123, "CACM 2020 Table 1; TPU v4 paper Table 4"),
    ("v4", 2, 4, 128, 1.050, 275, "TPU v4 paper (2 TCs x 4 MXUs, 1,050 MHz)"),
    ("v5e", 1, 4, 128, 1.5, 197, "Cloud docs (1 TC, 4 MXUs); scaling book (1.5 GHz)"),
    ("v5p", 2, 4, 128, None, 459, "Cloud docs; MXUs per core from scaling book; clock not published"),
    ("v6e", 1, 2, 256, None, 918, "Cloud docs (1 TC, 2 MXUs); scaling book (256x256); clock not published"),
]
rows = []
for g, c, m, s, f, pub, src in gens:
    per_cycle = c * m * s * s * 2           # FLOPs per clock
    if f:
        peak = per_cycle * f * 1e9 / 1e12
        rows.append({"gen": g, "flops_per_cycle": per_cycle, "clock_ghz": f, "peak_tf": round(peak, 1),
                     "published": pub, "ratio": round(peak / pub, 3), "src": src})
    else:
        need = pub * 1e12 / per_cycle / 1e9
        rows.append({"gen": g, "flops_per_cycle": per_cycle, "clock_needed_ghz": round(need, 2),
                     "published": pub, "src": src})
R["tpu_peaks"] = rows

# ---- 2. Running example: Llama 3.1 8B gate projection for one 8,192-token sequence -------
M, K, N = 8192, 4096, 14336
R["ex_flops"] = 2 * M * K * N                       # 9.62e11
R["ex_tiles_128"] = math.ceil(K / 128) * math.ceil(N / 128)
R["ex_tiles_256"] = math.ceil(K / 256) * math.ceil(N / 256)
R["ex_reuse_w"] = M          # each weight is used once per row of X
R["ex_reuse_x"] = N          # each activation is used once per output column
for name, tf in [("v5e", 197), ("v6e", 918), ("tpu7x", 2307)]:
    R["ex_ms_" + name] = round(R["ex_flops"] / (tf * 1e12) * 1e3, 2)

# ---- 3. Small animation example (5 x 4 times 4 x 4 on a 4 x 4 array) ----------------------
m, k, n = 5, 4, 4
R["anim"] = {"macs": m * k * n, "systolic_cycles": m + k + n - 2, "weight_load": k,
             "systolic_total_cycles": k + m + k + n - 2,
             "lane_cycles": math.ceil(m * n / 16) * k, "lane_operand_reads": 2 * m * k * n,
             "sys_edge_reads": m * k, "sys_weight_reads": k * n, "out": m * n,
             "lanes_needed": m * n}

R["anim"]["sys_reads"] = R["anim"]["sys_edge_reads"] + R["anim"]["sys_weight_reads"]
R["anim"]["sys_util_pct"] = round(100 * m * k * n / (16 * R["anim"]["systolic_total_cycles"]))
R["anim"]["lane_util_pct"] = math.floor(0.5 + 100 * m * k * n / (16 * R["anim"]["lane_cycles"]))
# reads per multiply-add for the running example on a 128 array: X once per 128 output columns, W once
R["ex_reads_per_mac"] = round(1 / 128 + 1 / 8192, 4)
R["ex_reads_ratio"] = round(2 / (1 / 128 + 1 / 8192))
R["pad_130_util"] = round(130 * 130 / (256 * 256), 3)

# Horowitz 2014, 45 nm: 16-bit FP mult 1.1 pJ, 32-bit FP add 0.9 pJ, register file access 6 pJ
R["e_mac_pj"] = 1.1 + 0.9
R["e_lane_rf_pj"] = 6              # register-file share of one instruction (Horowitz's add breakdown), not one read
R["e_ratio"] = round(R["e_lane_rf_pj"] / R["e_mac_pj"], 1)

# ---- 4. Pods ------------------------------------------------------------------------------
R["v4_ocs"] = 6 * 16 // 2                   # 48 OCSes: 6 faces x 16 links, opposite faces share
R["v4_cubes"] = 4096 // 64
R["ironwood_pod_ef_fp8"] = round(9216 * 4614 / 1e6, 1)     # 42.5
R["ironwood_pod_hbm_pb"] = round(9216 * 192 / 1e6, 2)       # 1.77 (decimal GB)
R["ironwood_pod_bf16_ef"] = round(9216 * 2307 / 1e6, 1)
R["v5p_ici_6links"] = 6 * 180                               # scaling book per-link both ways, 1.8e11
# scaling-book worked example: AllGather of 34 MB over one v5e axis of 4 chips
R["sb_ag_us"] = round(34e6 / 9e10 * 1e6)                     # 377 us with wraparound
R["sb_ag_nowrap_us"] = round(3 * 8.4e6 / 4.5e10 * 1e6)       # 560 us without
# 8B bf16 gradients (16.06 GB) all-reduced over one axis of 16 v5p chips (with wraparound):
grad = 8030261248 * 2
R["grad_gb"] = round(grad / 1e9, 2)
R["ar_v5p_axis_s"] = round(2 * grad / 1.8e11, 3)            # AllReduce = 2 x AllGather, V / W_axis
R["ar_v5p_3axes_s"] = round(2 * grad / (1.8e11 * 3), 3)
R["ar_v5p_nowrap_s"] = round(2 * 2 * grad / 1.8e11, 3)

# ---- 5. Precision mismatch in the El Capitan comparison ----------------------------------
# Trainium2: 128 x 128 PEs x 2 x 2.4 GHz per NeuronCore, 8 cores
R["trn2_core_tf"] = round(128 * 128 * 2 * 2.4e9 / 1e12, 1)
R["trn2_chip_tf"] = round(8 * 128 * 128 * 2 * 2.4e9 / 1e12)
# Fig. 2b, a NeuronCore's memories (NKI architecture guides): SBUF 128 partitions of 224 KiB; PSUM 128 partitions of 8 banks of 512 fp32
R["trn2_sbuf_mib"] = 128 * 224 // 1024                                       # 28
R["trn2_psum_bank_kib"] = 512 * 4 // 1024                                    # 2
R["trn2_psum_part_kib"] = 8 * R["trn2_psum_bank_kib"]                        # 16
R["trn2_psum_mib"] = 128 * R["trn2_psum_part_kib"] // 1024                   # 2
# AMD peaks from CUs x FLOPs per clock per CU x clock
R["mi300x_bf16"] = round(304 * 2048 * 2.1e9 / 1e12, 1)
R["mi355x_bf16"] = round(256 * 4096 * 2.4e9 / 1e12, 1)
R["mi300x_if"] = 7 * 128
R["mi355x_if"] = round(7 * 153.6, 1)
# Weights-only fit (decimal GB) and Cerebras "70B on four systems"
P = {"8B": 8030261248, "70B": 70553706496, "405B": 405853388800}
mem = {"groq_tsp": 220 * 2**20, "groq3": 128e9 / 256, "wse3": 44e9, "h100": 80e9, "b200": 180e9, "mi355x": 288e9, "tpu7x": 192 * 2**30}
R["fit_bf16"] = {k: {c: math.ceil(v * 2 / b) for c, b in mem.items()} for k, v in P.items()}
R["w70_gb"] = round(P["70B"] * 2 / 1e9, 1)
R["wse3_per_core_kb"] = round(44e9 / 900000 / 1e3, 1)
R["groq_mib_in_mb"] = round(220 * 2**20 / 1e6, 1)
R["v7x_cubes"] = 9216 // 64

R["elcap_ratio_claimed"] = round(42.5 / 1.7, 1)             # Google: "more than 24x"
R["ironwood_bf16_over_elcap"] = round(R["ironwood_pod_bf16_ef"] / 1.809, 1)

# Section 9 (added 2026-10-23): Intel Gaudi 3 from the Hot Chips 2024 slides
R["gaudi3_clock_ghz"] = round(1835e12 / (8 * 65536 * 2) / 1e9, 2)        # 1.75 (not stated on the slides)
R["gaudi3_scaleup_tbps"] = round(8 * 21 * 200 * 2 / 1000, 1)              # 67.2: 21 ports per card to 7 peers
R["gaudi3_scaleout_tbps"] = round(8 * 3 * 200 * 2 / 1000, 1)              # 9.6: 3 ports per card to the network
R["amd_board_links"] = 8 * 7 // 2                                          # 28
# Hero: GiB to GB for the chips whose memory is published in GiB
R["hero_tpu7x_gb"] = round(192 * 2**30 / 1e9, 1)                           # 206.2
R["hero_trn2_gb"] = round(96 * 2**30 / 1e9, 1)                             # 103.1
R["groq3_lpu_gb"] = 128 / 256                                              # 0.5

# ==== Lesson 10 (2026-12-18 course): the bench's world and the comparison on the token =================
# The course world (../../src/world/numbers.json, published.json) supplies the bench and destination numbers.
WORLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "world")
wn = json.load(open(os.path.join(WORLD, "numbers.json")))
tok = wn["token_qwen0_5b"]
L = {}
# the unit of work: the 8192 bf16 matmul on a 128 x 128 and a 256 x 256 array
n8 = 8192
L["mm_macs"] = n8 ** 3                                   # 549,755,813,888 multiply-adds
L["mm_tiles_128"] = (n8 // 128) ** 2                     # 4,096 weight tiles
L["mm_reads_per_mac_128"] = round(1 / 128 + 1 / n8, 4)   # 0.0079
L["mm_reads_per_mac_256"] = round(1 / 256 + 1 / n8, 4)   # 0.0040
L["mm_reads_ratio_128"] = round(2 / (1 / 128 + 1 / n8))  # 252
def tiled(M, K, N, R, C=None):
    C = C or R
    tk, tn = math.ceil(K / R), math.ceil(N / C)
    cyc = R + tk * tn * max(M, R) + (R + C - 2)
    return {"tiles": tk * tn, "cycles": cyc, "util": M * K * N / (R * C * cyc), "pad": K * N / (tk * R * tn * C)}
L["mm_util_128"] = round(100 * tiled(n8, n8, n8, 128)["util"], 1)
# the token's layers (Qwen2.5-0.5B-Instruct config: width 896, MLP 4,864, 2 KV heads of 64, head dim 64)
W, F = tok["width"], 4864
L["tok_width"], L["tok_mlp"] = W, F
L["tok_gate_b1_128"] = round(100 * tiled(1, W, F, 128)["util"], 2)       # decode batch 1, gate projection
L["tok_gate_b8_128"] = round(100 * tiled(8, W, F, 128)["util"], 1)
L["tok_gate_b64_128"] = round(100 * tiled(64, W, F, 128)["util"], 1)
L["tok_gate_b128_128"] = round(100 * tiled(128, W, F, 128)["util"], 1)
L["tok_gate_pad_256"] = round(100 * tiled(4096, W, F, 256)["pad"], 1)    # 896 pads to 1,024 on a 256 array
L["tok_gate_pad_128"] = round(100 * tiled(4096, W, F, 128)["pad"], 1)
L["tok_qk_256"] = round(100 * 64 / 256)                                   # head dim 64 down a 256-row array
L["tok_qk_128"] = round(100 * 64 / 128)
L["bench_1row_pct"] = round(100 * 1.6 / 220.7, 1)                         # lesson 4: 1 row, 1.6 TFLOP/s
# TPU peaks, lesson form: v5p needs 1.75 GHz at one multiply-add per cell per cycle;
# TPU7x (scaling book): 8 x 256 x 256 every 4 cycles per MXU = 2 multiply-adds per cell per cycle, at 2.2 GHz
L["v5p_flops_cycle"] = 2 * 4 * 128 * 128 * 2                              # 262,144
L["v5p_clock_needed"] = round(459e12 / L["v5p_flops_cycle"] / 1e9, 2)     # 1.75
L["v7x_mxu_flops_cycle"] = 8 * 256 * 256 * 2 // 4                         # 262,144 per MXU
L["v7x_peak_tf"] = round(2 * 2 * L["v7x_mxu_flops_cycle"] * 2.2e9 / 1e12)  # 2,307
L["v7x_one_mac_tf"] = round(2 * 2 * 256**2 * 2 * 2.2e9 / 1e12)          # 1,153: Ironwood counted with one multiply-add per cell per cycle, half of 2,307
L["v7x_mxu_tf"] = round(L["v7x_mxu_flops_cycle"] * 2.2e9 / 1e12)           # 577 (book: 5.8e14)
L["v6e_clock_needed_2mac"] = round(918e12 / (2 * L["v7x_mxu_flops_cycle"]) / 1e9, 2)  # 1.75
# ridge points (peak / bandwidth, FLOPs per byte): bench measured, others datasheet
ridge = {"bench": (220.7, 1684), "h100": (989.5, 3350), "tpu_v5p": (459, 2765), "ironwood": (2307, 7380),
         "mi300x": (1307.4, 5300), "mi355x": (2516.6, 8000), "trn2": (667, 2900), "b200": (2250, 8000), "groq3_fp8": (315000 / 256, 150000)}
L["ridge"] = {k: round(t * 1e12 / (g * 1e9)) for k, (t, g) in ridge.items()}
# the token's memory floor on each design: the bench's 990,031,616 bytes (weights + 160 positions of KV cache) / bandwidth
B = tok["decode"]["1"]["floor_ms"]["bytes"]
L["tok_bytes"] = B
bw = {"bench": 1684, "h100": 3350, "b200": 8000, "mi300x": 5300, "mi355x": 8000, "tpu_v5p": 2765, "ironwood": 7380, "trn2": 2900}
L["floor_us"] = {k: round(B / (g * 1e9) * 1e6) for k, g in bw.items()}
L["groq3_chips_tok"] = math.ceil(B / 500e6)                                # 2 LPUs of 500 MB
L["groq3_floor_us"] = round(B / L["groq3_chips_tok"] / 150e12 * 1e6, 1)   # each reads its half at 150 TB/s
L["groq3_floor_pipe_us"] = round(B / 150e12 * 1e6, 1)                     # 6.6: layers split, the chips one after the other
L["tok_gflop"] = round(2 * tok["params"] / 1e9, 2)                         # about 1 GFLOP of matmul work per token
L["wse3_floor_ns"] = round(B / 21e15 * 1e9)                                # 47 ns at 21 PB/s
# final polish: the SRAM rows' ridge check. WSE-3: Cerebras's 125 PFLOP/s is sparse fp16; no dense rate is published.
# SemiAnalysis (May 13 2026) estimates dense as 1/8 of it, 15.6 PFLOP/s (third-party estimate).
L["wse3_need_pf"] = round(2 * tok["params"] / (B / 21e15) / 1e15)          # 21: PFLOP/s to do the token's FLOPs in 47 ns
L["wse3_dense_est_pf"] = round(125 / 8, 1)                                  # 15.6
L["wse3_compute_ns"] = round(2 * tok["params"] / (125e15 / 8) * 1e9)        # 63: the token's FLOPs at the estimated dense rate
L["wse3_ridge_est"] = round(125e15 / 8 / 21e15, 2)                          # 0.74 FLOPs per byte, below the token's 1
L["wse3_ridge_sparse"] = round(125e15 / 21e15)                              # 6, with the sparse headline
# SRAM floors against the HBM chips only: fastest HBM (8 TB/s) over Groq, slowest (v5p) over the wafer
# section 2: the gate projection at batch 1 on v5p, array side against HBM side
L["gate_bytes_mb"] = round(896 * 4864 * 2 / 1e6, 1)                       # 8.7
L["gate_hbm_us_v5p"] = round(896 * 4864 * 2 / 2765e9 * 1e6, 1)            # 3.2
L["gate_array_us_v5p"] = round(266 * 128 / 8 / 1.75e9 * 1e6, 1)           # 2.4: 8 MXUs, implied 1.75 GHz
L["sram_gain_lo"] = round(B / 8e12 / (B / 150e12))                        # 19 (18.75): fastest HBM over Groq's layer-split floor (6.6 us)
L["sram_gain_hi"] = round(B / 2765e9 / (B / 21e15), -2)                    # 7,600
L["tsp_chips_tok"] = math.ceil(B / (220 * 2**20))                          # 5 TSPs
L["bench_graph_ms"] = tok["decode"]["1"]["graph_ms"]["value"]              # 2.404
L["groq3_lpus_70b"] = math.ceil(70553706496 * 2 / 500e6)                   # 283
L["groq3_racks_70b"] = round(70553706496 * 2 / 128e9, 2)                   # 1.1 racks of SRAM
L["groq3_lpu_pf_fp8"] = round(315 / 256, 2)                                # 1.23
L["groq3_ddr5_tb"] = 12
# pods with the course's gradients: the 0.5B guest's 988,065,536 bytes of bf16 gradients (lesson 8)
G = tok["weight_bytes"]
L["grad_mb"] = round(G / 1e6)
L["pod_axis_ms"] = round(2 * G / 180e9 * 1e3, 1)          # 11.0 (scaling book: 2V / W_axis)
L["pod_3axes_ms"] = round(2 * G / 540e9 * 1e3, 1)         # 3.7
L["pod_open_ms"] = round(2 * G / 90e9 * 1e3, 1)           # 22.0 (no wraparound: one-way links)
L["pod_axis_ring4_ms"] = round(2 * 3 / 4 * G / 180e9 * 1e3, 1)  # 8.2: lesson 8's 2(p-1)/p for p = 4
L["pod_3axes_exact_ms"] = round(2 * 3 / 4 * (1 + 1 / 4 + 1 / 16) * G / 540e9 * 1e3, 1)  # 3.6: rotated thirds, reduce-scatter then all-gather on X, Y, Z
L["gate_util_hbm_pct"] = round(100 * 896 * 4864 / (8 * 128 * 128 * (896 * 4864 * 2 / 2765e9) * 1.75e9), 1)  # 0.6: arrays idle while HBM delivers
L["groq3_ridge"] = round(1.23e15 / 150e12)                                       # 8 FLOPs per byte
L["groq3_hops_us"] = round(24 * 2 * 350e-9 * 1e6)                                 # 17: 2 exchanges per layer x 24 layers x 350 ns
# round 4: which arrangement is the floor once hops count. Qwen2.5-0.5B: 24 layers of 14,912,384 parameters, a tied 151,936 x 896 table
_layer = 896 * 896 * 2 + 896 + 2 * (896 * 128 + 128) + 3 * 896 * 4864 + 2 * 896   # q, o, q bias, k and v with biases, MLP, 2 norms
assert 24 * _layer + 151936 * 896 + 896 == tok["params"], "layer count"
L["groq3_layer_mb"] = round(_layer * 2 / 1e6, 1)                                   # 29.8 MB per layer in bf16
L["groq3_table_mb"] = round(151936 * 896 * 2 / 1e6)                                # 272 MB: the tied embedding table, read whole by the output layer
L["groq3_17layers_mb"] = round(17 * _layer * 2 / 1e6)                              # 507: no cut at a layer boundary alone fits 500 MB per chip
L["groq3_tp_total_us"] = round(L["groq3_floor_us"] + 24 * 2 * 0.35)               # 20: each layer split, 3.3 us + 16.8 us of hops
L["groq3_pipe_hops_us"] = round(2 * 0.35, 1)                                       # 0.7: to the second chip and back, per token
L["groq3_pipe_total_us"] = round(L["groq3_floor_pipe_us"] + 2 * 0.35, 1)           # 7.3
L["groq3_7layers_mb"] = round((151936 * 896 + 7 * _layer) * 2 / 1e6)            # 481: the table's chip with 7 layers
L["groq3_16layers_mb"] = round(16 * _layer * 2 / 1e6, 1)                         # 477.2: the first chip's 16 layers, before its share of the table
L["groq3_half_mb"] = round(B / 2 / 1e6)                                           # 495 each
L["groq3_bench_ratio"] = int(round(L["floor_us"]["bench"] / L["groq3_floor_pipe_us"], -1))  # 90 (89)
L["wse_measured_ms"] = round(1 / 1740.8 * 1e3, 2)                                 # 0.57 ms per token, gpt-oss-120B
L["wse_measured_over_floor"] = round(1 / 1740.8 / (B / 21e15), -3)              # about 12,000
L["gpu_pod_inside_ms"] = round(2 * 7 / 8 * G / 450e9 * 1e3, 1)                  # 3.8: NVLink level of the hierarchical all-reduce, 8 GPUs
L["gpu_pod_across_ms"] = round(2 * 767 / 768 * G / 8 / 50e9 * 1e3, 1)            # 4.9: each GPU's eighth over 768 servers at 50 GB/s
L["tpu_pod_ms"] = round(2 * G / 540e9 * 1e3, 1)                                # 3.7: v5p's largest slice, three axes, book's rule
# round 4: one job's largest v5p torus is 16 x 16 x 24 = 6,144 chips (Google's v5p page); 6,144 H100s are 768 servers
L["pod_job_chips"] = 16 * 16 * 24; L["pod_job_servers"] = 16 * 16 * 24 // 8
_rs = [15 / 16, 15 / 16 / 16, 23 / 24 / 256]                                    # reduce-scatter on axes 16, 16, 24, a piece shrinking each pass
L["tpu_pod_exact_ms"] = round(2 * sum(_rs) * G / 540e9 * 1e3, 2)                # 3.66 by rotated thirds (about 2V)
L["gpu_ring_latency_ms"] = round(2 * 767 * 5.6e-3, 1)                           # 8.6: a ring across 768 servers pays 2 x 767 latencies of 5.6 us (lesson 9)
L["gpu_tree_latency_ms"] = round(2 * math.log2(768) * 5.6e-3, 2)               # 0.11: a tree across them, 2 log2 768 latencies
L["tpu_pod_hops_ms"] = round(2 * (16 // 2 + 16 // 2 + 24 // 2) * 1e-3, 3)          # 0.056: the scaling book's latency count, half of each wrapped axis (sum |X_i| / 2) for the reduce-scatter and again for the all-gather, hops of about 1 us (the slice builder counts the same)
L["gpu_pod_uplink_pct"] = round(100 * 8 * 50 / (3072 * 50 / 7), 1)               # 1.8: 8 network rings each leave a pod once (lesson 9's layout), 8 x 50 GB/s against a pod's 7:1 uplinks (21.9 TB/s)
L["pod_axis_google_ms"] = round(2 * G / 200e9 * 1e3, 1)   # 9.9: Google's 1,200 GB/s per chip, 200 per link both ways
L["h100_ring4_ms"] = round(2 * 3 / 4 * G / 450e9 * 1e3, 1)     # 3.3: 4 H100s, exact ring, 450 GB/s each way
L["h100_row_book_ms"] = round(2 * G / 450e9 * 1e3, 1)          # 4.4: 4 H100s by the book's rule (2V / 450)
L["h100_pair_ms"] = round(2 * 1 / 2 * G / 450e9 * 1e3, 1)      # 2.2: lesson 8's pair
L["v5p_chip_each_way"] = 6 * 90                                 # 540
# AMD boards each way (lessons 8 and 9 compare links each way)
L["mi300x_each_way_link"] = 64; L["mi300x_each_way_agg"] = 7 * 64        # 448
L["mi355x_each_way_link"] = 76.8; L["mi355x_each_way_agg"] = round(7 * 76.8, 1)   # 537.6
# Ironwood pod memory: decimal against binary
L["iw_pod_pb_dec"] = round(9216 * 192e9 / 1e15, 2)        # 1.77 (Google: GB)
L["iw_pod_pb_gib"] = round(9216 * 192 * 2**30 / 1e15, 2)  # 1.90
L["iw_pod_pib"] = round(9216 * 192 * 2**30 / 2**50, 2)    # 1.69
# wafer against dies, reticle
L["wse_over_h100"] = round(46225 / 814, 1); L["wse_over_tsp"] = round(46225 / 725, 1); L["reticle_mm2"] = 26 * 33
L["wse_cores_used_pct"] = round(100 * 900000 / 970000)
L["wse_spare_gb"] = round(44 - B / 1e9, 1)
R["L"] = L

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "out"), exist_ok=True)
with open(os.path.join(here, "out", "recompute.json"), "w") as fh:
    json.dump(R, fh, indent=1)
for k_, v in R.items():
    print(k_, v)

"""check_embed.py: the numbers the Reading tab states from the runs must match out/lesson_numbers.json (written by lesson_numbers.py),
and every figure must have drawn. python3 src/check/check_embed.py (after bash src/build.sh); exits 1 on any number not found."""
import json, os, re, sys, html
H = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(H, "../out/lesson_numbers.json")))
s = open(os.path.join(H, "../../index.html")).read()
a, b = s.index('id="t-read"'), s.index('id="t-adv"')
t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<script.*?</script>|<style.*?</style>", " ", s[a:b], flags=re.S)))
t = re.sub(r"\s+", " ", t)
c = lambda v, d=1: f"{v:,.{d}f}"
cp, co, ab, ac, dd, tr, pb = L["copy"], L["coll"], L["ab_copy"], L["ab_coll"], L["ddp"], L["trace"], L["pub"]
r16 = dd["rows"][1]; r4 = dd["rows"][0]; cc = L["conc"]
want = [c(cp["h2d_pinned_gbps"], 2), c(cp["d2h_pinned_gbps"], 2), c(cp["h2d_pageable_gbps"], 2), c(cp["d2h_pageable_gbps"], 2), c(cp["gpu1_h2d_pinned_gbps"], 2),
        c(cp["gpu1_d2h_pinned_gbps"], 2), c(cp["h2d_pinned_1gib_ms"]) + " ms", c(cp["h2d_pageable_1gib_ms"]) + " ms", c(cp["h2d_4096_pinned_us"], 2), c(cp["h2d_4096_pageable_us"], 2),
        c(cp["h2d_65536_pinned_us"], 2), c(cp["h2d_65536_pageable_us"], 2), f"{cp['h2d_pinned_frac_raw']:.0f}%",
        c(ab["alpha_read_us"], 2) + " µs", c(ab["read_token_1792_us"], 2), c(ab["read_grads_ms"]) + " ms", f"{ab['n_half_read_kb']:.0f} KB", c(ab["read_pred_4194304_us"]), c(ab["meas_4194304_us"]),
        c(ab["read_pred_1mib_us"]), c(ab["meas_1mib_us"]), f"{ab['token_alpha_share']:.0f}%", c(ab["alpha_us"], 2) + " µs", c(ab["beta_gbps"]) + " GB/s",
        c(L["p2p"]["g0g1_1gib_gbps"]) + " GB/s", c(L["p2p"]["g0g1_1gib_ms"]) + " ms", c(L["p2p"]["g0g1_64kib_us"]),
        c(cc["g0_both_directions"]["each"]), c(cc["g0_both_directions"]["total"]), c(cc["both_gpus_h2d"]["each"]), c(cc["both_gpus_h2d"]["total"]),
        c(cc["both_gpus_both_directions"]["each"]), c(cc["both_gpus_both_directions"]["total"]), c(cc["both_gpus_d2h"]["total"]),
        c(co["all_reduce"]["at_1gib_ms"]) + " ms", c(co["all_gather"]["at_1gib_ms"]) + " ms", c(co["all_gather"]["floor_us"]) + " µs", c(co["reduce_scatter"]["floor_us"]) + " µs", c(co["broadcast"]["floor_us"]) + " µs", c(co["reduce_scatter"]["at_1gib_ms"]) + " ms", c(co["broadcast"]["at_1gib_algbw"]) + " GB/s",
        c(co["all_gather"]["at_1gib_algbw"]), c(co["all_gather"]["at_1gib_busbw"]), c(co["reduce_scatter"]["at_1gib_algbw"]), c(co["reduce_scatter"]["at_1gib_busbw"]),
        c(ac["alpha_read_us"]) + " µs", c(ac["beta_read_gbps"]) + " GB/s", f"{ac['n_half_read_kb']:.0f} KB",
        c(ac["token_1792_meas_us"]) + " µs", c(ac["read_grads_ms"]) + " ms", c(L["coll_reps"]["min"]) + " to " + c(L["coll_reps"]["max"]),
        c(L["proto"]["ll"]["floor_us"]), c(L["proto"]["ll"]["busbw_plateau"]) + " GB/s", c(L["proto"]["simple"]["busbw_plateau"]) + " GB/s", c(L["proto"]["simple"]["floor_us"]),
        c(r16["local_ms"]) + " ms", c(r16["ddp_ms"]) + " ms", c(r4["local_ms"]), c(r4["ddp_ms"]), f"{r16['tps_two']:,.0f}", f"{r16['tps_one'] / 1000:.1f}".replace(".", ",") + "00",
        c(dd["grad_ar_ms"]) + " ms", c(L["overlap"]["allreduce_gbps"]) + " GB/s", c(L["overlap_nospin_allreduce"]),
        c(L["overlap_bound"]["ms_at_flat"]) + " ms", "about " + c(L["p2p"]["staged_host_traffic"], 0) + " (2", c(L["host_mem_peak"]["ddr5_5600_2ch"]), c(L["host_mem_peak"]["ddr5_3600_2ch"]) + " GB/s",
        f"{L['pub']['split_link']:.0f} times from the link", c(L["pub"]["split_staging"]) + " from the staging", c(L["buckets"]["first_mb"]) + " MB", c(L["buckets"]["last_mb"]) + " MB",
        str(L["buckets"]["n_mid"]) + " buckets of " + c(L["buckets"]["mid_mb"]) + " MB", c(L["buckets"]["mid_ms_min"]) + " to " + c(L["buckets"]["mid_ms_max"]) + " ms",
        f"{L['buckets']['last_extra_mb']:.0f} MB of layer 0", c(L["tp"]["train_bytes_mb"]) + " MB", f"about {L['tp']['train_bench_ms']:.0f} ms", f"about {L['tp']['train_h100_ms']} ms", str(tr["allreduce_kernels"]) + " sums", f"{r16['speedup']:.2f}", f"{r4['speedup']:.2f}",
        c(tr["step_span"]) + " ms", c(tr["compute_union"]), c(tr["nccl_union"]), c(tr["idle_ms"]) + " ms", c(tr["first_nccl_ms"]) + " ms", c(tr["last_nccl_ms"]) + " ms",
        c(L["overlap"]["allreduce"]) + " ms", c(L["overlap"]["matmuls"]) + " alone", c(L["overlap"]["both"]) + " ms",
        c(L["overlap_bound"]["ms"]) + " ms", f"{L['overlap_bound']['tps']:,.0f}", f"{L['overlap_bound']['speedup']:.2f} times",
        str(L["tp"]["allreduces"]) + " all-reduces", c(L["tp"]["total_ms"], 2) + " ms", c(pb["h100_ring_2_ms"]) + " ms", c(pb["h100_ring_8_ms"]) + " ms",
        f"{pb['h100_over_bench_exchange']:.0f} times", f"{pb['b200_over_bench_exchange']:.0f} times", c(pb["nvl72_bytes_gb"], 2) + " GB", f"{pb['nvl72_steps']} steps",
        f"{pb['h100_ring_2_ms_at81']} to {pb['h100_ring_2_ms_at76']} ms", f"{pb['h100_ring_8_ms_at81']} to {pb['h100_ring_8_ms_at76']} ms",
        f"{L['ratio_dram_over_allreduce']:.0f} times", c(L["ring8_bytes_gb"], 2) + " GB", c(L["pcie"]["raw_x8_gbps"]) + " GB/s"]
bad = [w for w in want if w not in t]
# every figure placeholder must hold a drawing after the page's scripts run: checked in a browser by verify_layout and tabshot; here only that each id exists
ids = ["l8-f0", "l8-f1", "l8-f2", "l8-f3", "l8-f4", "l8-f5", "l8-f5b", "l8-f6", "l8-f7", "l8-ladder"]
bad += [f"#{i} missing" for i in ids if f'id="{i}"' not in s]
print(f"check_embed: {len(want)} numbers, {len(bad)} missing" + (": " + ", ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)

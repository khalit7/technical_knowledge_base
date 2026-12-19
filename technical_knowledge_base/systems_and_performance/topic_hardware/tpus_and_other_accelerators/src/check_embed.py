"""Confirm that numbers in the page's prose and tables match out/recompute.json and that the
Reading animation embeds exactly case 0 of out/systolic_ref.json. Run from src/: python3 check_embed.py"""
import json, re, os
here = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(here, "..", "index.html"), encoding="utf-8").read()
R = json.load(open(os.path.join(here, "out", "recompute.json")))
ref = json.load(open(os.path.join(here, "out", "systolic_ref.json")))
fmt = lambda x, d=0: f"{x:,.{d}f}"
pk = {r["gen"]: r for r in R["tpu_peaks"]}
a = R["anim"]
need = [
    (f"{R['ex_flops'] / 1e11:.2f} &times; 10<sup>11</sup>", "running example FLOPs"),
    (f"{R['ex_tiles_128'] // 112} &times; 112 = {fmt(R['ex_tiles_128'])} tiles", "tiles on 128"),
    (f"= {R['ex_reads_per_mac']}", "reads per multiply-add"),
    (f"{a['systolic_total_cycles']} cycles against {a['lane_cycles']}", "animation cycles"),
    (f"read storage {a['sys_reads']} times against {a['lane_operand_reads']}", "animation reads"),
    (f"{round(100 * R['pad_130_util'])}% of the 4", "padding 130"),
    (f"{fmt(pk['v1']['peak_tf'], 1)} TOPS", "v1"), (f"{fmt(pk['v2']['peak_tf'], 1)} TF", "v2"),
    (f"{fmt(pk['v3']['peak_tf'], 1)} TF", "v3"), (f"{fmt(pk['v4']['peak_tf'], 1)} TF", "v4"),
    (f"{fmt(pk['v5e']['peak_tf'], 1)} TF", "v5e"),
    (f"needs {pk['v5p']['clock_needed_ghz']} GHz", "v5p clock"), (f"needs {pk['v6e']['clock_needed_ghz']} GHz", "v6e clock"),
    (f"{R['ar_v5p_axis_s']:.3f} s", "all-reduce one axis"), 
    (f"{R['v7x_cubes']} cubes of 64", "Ironwood cubes"),
    (f"{R['ironwood_pod_hbm_pb']} PB", "pod HBM"), (f"{R['ironwood_pod_bf16_ef']} EF", "pod bf16"),
    (f"{R['w70_gb']} GB / 44 GB", "Cerebras 70B"), (f"= {R['wse3_per_core_kb']} KB", "WSE-3 per core"),
    (f"{R['groq_mib_in_mb']} MB", "Groq MiB"), (f"= {R['trn2_core_tf']} TFLOPS per core", "Trn2 core"),
    (f"= {R['trn2_chip_tf']} TFLOPS", "Trn2 chip"), (f"153.6 and {fmt(R['mi355x_if'], 1)} GB/s on MI355X", "MI355X IF, AMD's both-ways count"),
    (f"{R['grad_gb']} GB", "8B gradients"),
    (f"= {R['gaudi3_clock_ghz']} GHz", "Gaudi 3 clock"), (f"= {R['gaudi3_scaleup_tbps']})", "Gaudi 3 scale-up"),
    (f"8 &times; 7 / 2 = {R['amd_board_links']} links", "AMD board links"),
    (f"128 &times; 224 KiB = {R['trn2_sbuf_mib']} MiB", "Trn2 SBUF"), (f"512 &times; 4 B = {R['trn2_psum_bank_kib']} KiB a bank", "PSUM bank"),
    (f"8 banks = {R['trn2_psum_part_kib']} KiB per partition, 128 &times; {R['trn2_psum_part_kib']} KiB = {R['trn2_psum_mib']} MiB", "PSUM total"),
]
# lesson 10 (the Reading tab): every number from recompute.py's key L
L = R["L"]
need += [
    (f"reads per multiply-add fall to 1/128 + 1/8,192 = {L['mm_reads_per_mac_128']}", "reads per MAC, 128"),
    (f"1/256 + 1/8,192 = {L['mm_reads_per_mac_256']:.4f}", "reads per MAC, 256"),
    (f"(8,192 / 128)<sup>2</sup> = {fmt(L['mm_tiles_128'])} weight tiles", "8192 matmul tiles"),
    (f"<b>{L['tok_gate_b1_128']}%</b> utilisation", "token batch 1"),
    (f"batch of 8 sequences it is {L['tok_gate_b8_128']}%, of 64 it is {L['tok_gate_b64_128']}%, of 128 it is {L['tok_gate_b128_128']}%", "token batches"),
    (f"only {L['tok_gate_pad_256']}% of the cells", "token width padding"),
    (f"would need {L['v5p_clock_needed']} GHz", "v5p clock, lesson"),
    (f"that is {fmt(L['v7x_one_mac_tf'])} TFLOP/s, half of Google's published {fmt(L['v7x_peak_tf'])}", "TPU7x one multiply-add"),
    (f"2 &times; 2 &times; 256<sup>2</sup> &times; 2 &times; 2 FLOPs &times; 2.2 GHz = {fmt(L['v7x_peak_tf'])} TFLOP/s", "TPU7x peak"),
    (f"2 &times; 988 MB / 180 GB/s = {L['pod_axis_ms']} ms", "pod axis"),
    (f"about a third of one axis's time, {L['pod_3axes_ms']} ms, summed over all 64 chips", "pod three axes"),
    (f"about {round(L['tpu_pod_hops_ms'],2)} ms on the torus, {L['gpu_tree_latency_ms']} ms on the GPUs (aside)", "pod latencies, main line"),
    (f"at SemiAnalysis's estimate of {L['wse3_dense_est_pf']} PFLOP/s", "WSE-3 dense estimate"),
    (f"about {L['wse3_compute_ns']} ns", "WSE-3 compute time"),
    (f"{L['wse3_need_pf']} PFLOP/s", "WSE-3 rate needed"),
    (f"the ridge is near {L['wse3_ridge_est']}", "WSE-3 ridge estimate"),
    (f"the ridge is about {L['wse3_ridge_sparse']} FLOPs per byte", "WSE-3 ridge, sparse headline"),
    (f"the whole cube, {L['pod_3axes_exact_ms']} ms rather than {L['pod_3axes_ms']}", "pod cube exact"),
    (f"<td>{L['pod_3axes_ms']} ms</td>", "pod table cube"),
    (f"4 H100s give {L['h100_ring4_ms']} ms rather than {L['h100_row_book_ms']}", "H100 exact ring"),
    (f"<td>{L['h100_row_book_ms']} ms</td>", "pod table H100"),
    (f"of a pod's uplinks, about {L['gpu_pod_uplink_pct']}%", "H100 uplink share"),
    (f"<td>{L['pod_open_ms']} ms</td>", "pod table slice"),
    (f"the arrays are busy about {L['gate_util_hbm_pct']}%", "gate busy with HBM"),
    (f"a ridge of about {L['groq3_ridge']} FLOPs per byte", "LPU ridge"),
    (f"&asymp; {L['groq3_hops_us']} &micro;s of hops, about {L['groq3_tp_total_us']} &micro;s in all", "Groq hops, each layer split"),
    (f"about {L['groq3_pipe_total_us']} &micro;s in all", "Groq floor with its hops"),
    (f"halves the reading to {L['groq3_floor_us']} &micro;s", "Groq each layer split"),
    (f"about {L['groq3_bench_ratio']} times lower than the bench's", "Groq against the bench"),
    (f"24 layers is {L['groq3_layer_mb']} MB in bf16", "layer size"),
    (f"is {L['groq3_table_mb']} MB (151,936", "table size"),
    (f"17 layers, {L['groq3_17layers_mb']} MB", "17 layers"),
    (f"at most 7 layers ({L['groq3_7layers_mb']} MB)", "7 layers and the table"),
    (f"16 layers ({L['groq3_16layers_mb']} MB)", "16 layers"),
    (f"about {L['groq3_half_mb']} MB each", "halves"),
    (f"2 log<sub>2</sub> 768 latencies of 5.6 &micro;s, {L['gpu_tree_latency_ms']} ms", "tree latency"),
    (f"2 &times; (8 + 8 + 12) = 56 hops: about {round(L['tpu_pod_hops_ms'],2)} ms", "torus latency"),
    (f"<td>{L['groq3_floor_pipe_us']} &micro;s</td>", "Fig. 9 table Groq"),
    (f"largest v5p torus is {L['pod_job_chips']:,} chips", "largest v5p job"),
    (f"{L['pod_job_chips']:,} H100s are {L['pod_job_servers']} servers", "H100 servers"),
    (f"a ring across {L['pod_job_servers']} would add {L['gpu_ring_latency_ms']} ms (2 &times; 767", "ring latency"),
    (f"{L['wse_measured_ms']} ms per token, is for a different", "WSE measured"),
    (f"over NVLink (2 &times; 7/8 &times; <i>V</i> / 450 = {L['gpu_pod_inside_ms']} ms)", "GPU pod inside"),
    (f"(2 &times; <i>V</i>/8 / 50 = {L['gpu_pod_across_ms']} ms)", "GPU pod across"),
    (f"about 2<i>V</i> / 540 GB/s = {L['tpu_pod_ms']} ms", "TPU pod"),
    (f"B200 2,250 / 8,000 = {L['ridge']['b200']}", "B200 ridge"),
    (f"{L['pod_axis_google_ms']} ms for the row of 4, not {L['pod_axis_ms']}", "pod on Google's link figure"),
    (f"a third of a v5p chip's {L['v5p_chip_each_way']} GB/s", "v5p per chip each way"),
    (f"about {L['sram_gain_lo']} to {fmt(L['sram_gain_hi'])} times below", "SRAM gain over HBM"),
    (f"loading the tiles takes about {L['gate_array_us_v5p']} &micro;s, but reading the layer's 896 &times; 4,864 &times; 2 bytes = {L['gate_bytes_mb']} MB takes {L['gate_hbm_us_v5p']} &micro;s", "gate array vs HBM"),
    (f"to {L['ridge']['mi355x']} on the MI355X (Ironwood {L['ridge']['ironwood']})", "ridge range"),
    (f"twice the time, {L['pod_open_ms']} ms (the book's rule, a model)", "pod no wraparound"),
    (f"2<i>V</i> / 450 GB/s = {L['h100_row_book_ms']} ms against the row's {L['pod_axis_ms']}", "H100 row main line"),
    (f"gives {L['pod_axis_ring4_ms']} ms rather than {L['pod_axis_ms']}", "pod exact ring"),
    (f"({L['iw_pod_pb_gib']:.2f} PB, {L['iw_pod_pib']} PiB, from 192 GiB per chip)", "Ironwood pod GiB"),
    (f"7 &times; 64 = {L['mi300x_each_way_agg']} GB/s each way", "MI300X each way"),
    (f"{L['mi355x_each_way_link']} GB/s each way, {L['mi355x_each_way_agg']} for all seven", "MI355X each way"),
    (f"990 MB / 150 TB/s = <b>{L['groq3_floor_pipe_us']} &micro;s</b>", "Groq floor, layers split"),
    (f"500 MB = {L['groq3_lpus_70b']}", "Groq 70B"),
    (f"21 PB/s = <b>{L['wse3_floor_ns']} ns</b>", "WSE-3 floor"),
    (f"with {L['wse_spare_gb']:.0f} GB to spare", "WSE-3 spare"),
    (f"= {L['wse_over_h100']} (H100)", "wafer over die"),
    (f"26 &times; 33 mm = {L['reticle_mm2']} mm<sup>2</sup>", "reticle"),
]
for k, v in L["floor_us"].items():
    need.append((f"{v} &micro;s", f"floor {k}"))
for k in ("bench", "tpu_v5p", "ironwood"):
    need.append((f"= {L['ridge'][k]}", f"ridge {k}"))
bad = 0
for s, what in need:
    if s not in html:
        bad += 1; print("MISSING", what, repr(s))
assert 240 <= R["ex_reads_ratio"] <= 260 and "about 250 times fewer" in html, "reads ratio"
# the animation's embedded matrices are case 0 of the reference
c0 = ref["cases"][0]
m = re.search(r"const X=(\[\[.*?\]\]);\s*const W=(\[\[.*?\]\]);", html)
assert m and json.loads(m.group(1)) == c0["X"] and json.loads(m.group(2)) == c0["W"], "animation matrices differ from systolic_ref case 0"
print(f"check_embed: {len(need) - bad} of {len(need)} prose numbers found; animation matrices = reference case 0" if not bad else f"check_embed: {bad} missing")
raise SystemExit(1 if bad else 0)

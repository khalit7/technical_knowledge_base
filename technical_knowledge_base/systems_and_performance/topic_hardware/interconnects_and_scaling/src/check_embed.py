"""Checks after sh build.sh: (1) the page embeds exactly out/expected.json (minus the test cases) as window.IC, so every
chart and JS-filled number is the recorded output; (2) numbers written by hand in the prose agree with the data;
(3) no private patterns. Usage: python3 check_embed.py   (exit 1 on any failure)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(HERE, "..", "index.html"), encoding="utf-8").read()
exp = json.load(open(os.path.join(HERE, "out", "expected.json")))
page = {k: v for k, v in exp.items() if k not in ("simcases", "fabcases")}
m = re.search(r"window\.IC=(\{.*?\});\n", html, re.S)
bad = 0
if not m or json.loads(m.group(1)) != page:
    print("FAIL: embedded window.IC differs from out/expected.json"); bad += 1
else:
    print("ok: embedded data equals out/expected.json")

E, P, F, N, L = exp["ex"], exp["par"], exp["fab"], exp["nhalf"], exp["l9"]
pub = {p["id"]: p for p in exp["pub"]}
nvl = 3.33 + 65536 / 450e9 * 1e6
ib = 2.8 + 65536 / 50e9 * 1e6
# (literal as written in the HTML source, value from the data, value the prose states, how it is derived)
claims = [
    # lesson 9 (Reading tab): from OUT["l9"]
    ("400 TFLOP/s; 889 and 8,000", L["llama"]["I_nvl"], 889, "F / NVLink 4 beta"),
    ("889 and 8,000</td>", L["llama"]["I_nic"], 8000, "F / NIC beta"),
    ("Tensor parallelism 8 inside the server: 8.5%", 100 * L["llama"]["tp_nvl"], 8.5, "TP comm / compute on NVLink"),
    ("The same tensor parallelism across the NIC: 77%", 100 * L["llama"]["tp_nic"], 77, "TP comm / compute on the NIC"),
    ("1.77 = 43% of the time", 100 * L["llama"]["tp_wait_nic"], 43, "r / (1 + r)"),
    ("Pipeline across servers: 0.35%", 100 * L["llama"]["pp_ratio"], 0.35, "PP comm / compute"),
    ("= 18.9 GB: 0.38 s", L["llama"]["dp_bytes"] / 1e9, 18.9, "FSDP bytes per GPU per step"),
    ("67 MB, 1.34 ms on the NIC", L["llama"]["pp_comm_ms"], 1.34, "PP bytes / 8 / 50 GB/s"),
    ("against 386 ms for the stage", L["llama"]["pp_comp_ms"], 386, "stage matmuls per micro-batch"),
    ("stage's 7.875 layers", 126 / 16, 7.875, "layers per stage"),
    ("2.42 GFLOP, so about 10,500 FLOPs per byte", 72 * 16384**2 / 8 / 229376, 10500, "TP FLOPs per byte, rounded to 100"),
    ("about 2.3 million FLOPs per byte", L["llama"]["pp_comp_ms"] / 1e3 * L["llama"]["F"] / (L["llama"]["pp_bytes"] / 8) / 1e6, 2.3, "PP FLOPs per byte sent"),
    ("about 15 times less network time (644 &divide; 42.9)", L["hier"]["flat"] / L["hier"]["t_out"], 15, "flat over across level"),
    ("here 1 in 24 does", L["llama"]["reps_per_pod"], 24, "replicas per pod"),
    ("18.9 GB: 0.38 s", L["llama"]["dp_s"], 0.38, "FSDP seconds"),
    ("131,072 FLOPs = 6.2 s", L["llama"]["step_s"], 6.2, "step time floor"),
    ("&ndash; / 6.1%", 100 * L["llama"]["dp_frac"], 6.1, "FSDP share"),
    ("could offer 153.6 TB/s", L["llama"]["pod"] * 50 / 1000, 153.6, "pod NIC bandwidth"),
    ("its uplinks carry 21.9 TB/s", L["llama"]["pod_up"] / 1000, 21.9, "pod / 7"),
    ("= 6.4 TB/s", L["llama"]["ring_out"] / 1000, 6.4, "128 rings x 50 GB/s"),
    ("uplinks carry at 7:1, 29%", 100 * L["llama"]["ring_out_frac"], 29, "rings / uplinks"),
    ("50 &divide; 7 = 7.1 GB/s", L["llama"]["per_gpu_cross"], 7.1, "oversubscribed share"),
    ("so their times add: 66.8 ms", 1e3 * L["hier"]["t_in"], 66.8, "hierarchical, NVLink levels 1 + 3"),
    ("of NVLink against 42.9 ms", 1e3 * L["hier"]["t_out"], 42.9, "hierarchical, network level"),
    ("50 GB/s = 42.9 ms", 1e3 * L["hier"]["t_out"], 42.9, "hierarchical, network level"),
    ("AWS measured 66.1 ms, 9.7", 1e3 * L["hier"]["meas"], 66.1, "published"),
    ("66.1 ms, 9.7 times", L["hier"]["speedup_meas"], 9.7, "flat / measured"),
    ("(17.18 GB &divide; 66.1 ms &times; 2 &times; 15/16)", 17.179869184 / L["hier"]["meas"] * 1.875, 487.09, "busbw definition"),
    ("ignores the servers: 644 ms", 1e3 * L["hier"]["flat"], 644, "flat ring"),
    ("16,383 latencies, 183 ms", 1e3 * L["lat"]["16384"]["ring"], 183, "ring latency term"),
    ("5.6 &micro;s = 22.9 ms", 1e3 * L["lat"]["2048"]["ring"], 22.9, "ring over servers"),
    ("28 latencies, 0.16 ms", 1e3 * L["lat"]["16384"]["tree"], 0.16, "tree latency term"),
    ("50 GB/s = 140 KB", L["nhalf_ib"] / 1e3, 140, "alpha x beta on IB"),
    ("plateaus at 13.1 GB/s from 16 MiB", L["bench"]["l8_busbw"], 13.1, "lesson 8 NCCL, warm run"),
    ("all-reduce at 13.1 GB/s of bus", L["bench"]["l8_busbw"], 13.1, "lesson 8 NCCL, warm run"),
    ("(10.1 &micro;s in lesson 8", L["bench"]["l8_floor_us"], 10.1, "lesson 8 floor"),
    ("229,376 bytes", 16 * 7 / 8 * 16384, 229376, "TP bytes per token per layer"),
    ("/ 8 = 2.42 GFLOP", 72 * 16384**2 / 8 / 1e9, 2.42, "TP FLOPs per token per layer"),
    ("(compute 6.04 &micro;s;", 72 * 16384**2 / 8 / 400e12 * 1e6, 6.04, "compute time"),
    ("889 &divide; 10,500 = 8.4%", 2 * 7 * L["llama"]["I_nvl"] / (9 * 16384) * 100, 8.4, "2(t-1)I/(9h), NVLink"),
    ("8,000 &divide; 10,500 = 76%", 2 * 7 * L["llama"]["I_nic"] / (9 * 16384) * 100, 76, "2(t-1)I/(9h), NIC"),
    ("NVLink 0.51, NIC 4.59 &micro;s", 229376 / 450e9 * 1e6, 0.51, "TP bytes over NVLink, us"),
    ("NIC 4.59 &micro;s)", 229376 / 50e9 * 1e6, 4.59, "TP bytes over the NIC, us"),
    ("0.77 &divide; 1.77 = 43%", 100 * L["llama"]["tp_nic"] / (1 + L["llama"]["tp_nic"]), 43, "r / (1 + r)"),
    ("GPU 1 at 24.2 GB/s", L["bench"]["l8_g0g1"], 24.2, "lesson 8 staged copy"),
    ("<td class=\"n\">3.17 billion</td>", L["llama"]["Pshard"] / 1e9, 3.17, "P / 128"),
    ("12<i>h</i>&sup2; = 0.99", (2 * 16384**2 + 2 * 16384 * 1024 + 3 * 16384 * 53248) / (12 * 16384**2), 0.99, "405B layer over 12h^2"),
    ("16M tokens; 131,072", L["llama"]["tok_rep"], 131072, "16M / 128"),
    ("126 &divide; 16</td>", 126 / 16, 7.9, "layers per stage"),
    ("8 lanes each, 31.5 GB/s", L["bench"]["pcie_x8_raw"], 31.5, "PCIe 5.0 x8"),
    ("with 64 ports that is 2,048", L["fat"]["two"], 2048, "k^2/2"),
    ("NVLink's n<sub>&frac12;</sub> is about 1.5 MB", N["nvl4"] / 1e6, 1.5, "alpha x beta"),
    ("NVLink: 3.33 &micro;s + 65,536 / 450 GB/s = 3.48 &micro;s", nvl, 3.48, "alpha-beta"),
    ("65,536 / 50 GB/s = 4.11 &micro;s", ib, 4.11, "alpha-beta"),
    ("Ratio 1.18", ib / nvl, 1.18, "ratio"),
    ("buffer per GPU: 28.1 GB at 16.06 GB", 1.75 * E["grad8"] / 1e9, 28.1, "2(n-1)/n S"),
    ("buffer three times: 48.2 GB", 3 * E["grad8"] / 1e9, 48.2, "log2 n S"),
    ("about 57% of the ring's time", 100 * E["ar8_nvls"] / E["ar8_nvl"], 57, "S vs 1.75 S"),
    ("giving 0.56 s and 62 ms", E["ar8_ib"], 0.56, "ring 8 over IB"),
    ("0.56 s and 62 ms (", E["ar8_nvl"] * 1e3, 62, "ring 8 over NVLink"),
    ("<b id=\"ic-epB\">86,016 bytes</b>", P["ep"]["bytes"], 86016, "4 x (h + 2h)"),
    ("<b id=\"ic-epT\">1.72 &micro;s</b>", P["ep"]["t_us"], 1.72, "bytes / 50 GB/s"),
    ("= <b>0.79 GFLOP</b>", P["ep"]["flops"] / 1e9, 0.79, "9 x 3 x h x 2048 x 2"),
    ("<b id=\"ic-epF\">461 TFLOP/s</b>", P["ep"]["need_tflops"], 461, "flops / time"),
    ("(F = 396 TFLOP/s)", P["F"] / 1e12, 396, "989.5 x 0.4"),
    ("breaks even at about 5,300 tokens", P["ib"]["dp_tokens"], 5300, "2I/3 over 400G"),
    ("about 131,000 tokens each", 16 * 2 ** 20 / 128, 131000, "16M / 128 replicas"),
    ("communication is 141% of the compute", 100 * P["tp70"]["ib"], 141, "parent calculator"),
    ("wait about 59% of the time", 100 * P["tp70"]["wait_ib"], 59, "r / (1 + r)"),
    ("105 &divide; 127 = 83%", 100 * F["cross_frac"], 83, "cross-rail cross-server share"),
    ("Rings reach 76 to 81%", 100 * pub["b200_ring"]["frac"], 76, "B200 ring"),
    ("76 to 81% of NVLink", 100 * pub["h200_ring"]["frac"], 81, "H200 ring"),
    ("73 to 101% of the model", 100 * pub["b200x4"]["frac"], 73, "4 x 8 B200"),
    ("to 101% of the model", 100 * pub["p5x2"]["frac"], 101, "2 x p5"),
    ("1.29 times the ring on H200", pub["h200_nvls"]["meas"] / pub["h200_ring"]["meas"], 1.29, "NVLS / ring"),
    ("1.23 times on B200", pub["b200_nvls"]["meas"] / pub["b200_ring"]["meas"], 1.23, "NVLS / ring"),
    ("n<sub>&frac12;</sub> of about 315 KB", N["pcie5"] / 1e3, 315, "PCIe alpha x beta (assumed alpha)"),
    ("16.06 GB / 180 GB/s = 0.178 s", 2 * E["grad8"] / 180e9, 0.178, "ring all-reduce on one v5p axis, scaling book form"),
    ("0.059 s over all three axes", 2 * E["grad8"] / 180e9 / 3, 0.059, "three axes divide the time by 3"),
    ("against 62.5 ms over 8 H100s", E["ar8_nvl"] * 1e3, 62.5, "ring 8 over NVLink"),
    ("6 &times; 16 / 2 = 48 switches", 6 * 16 / 2, 48, "faces x links / 2"),
    ("with 64 ports that is 2,048 and 65,536", 64 ** 2 / 2, 2048, "k^2/2"),
    ("2,048 and 65,536", 64 ** 3 / 4, 65536, "k^3/4"),
]
for lit, val, want, how in claims:
    if lit not in html:
        print("FAIL: literal not found:", lit); bad += 1; continue
    if abs(val - want) > 0.011 * max(1, abs(want)) + (0.5 if want >= 50 else 0):
        print(f"FAIL: {lit!r}: data gives {val}, prose says {want} ({how})"); bad += 1
    else:
        print(f"ok: {lit[:60]!r} = {val:.4g} ({how})")
for priv in ("Users/", "Users-", "glpat", "sk-ant"):
    if priv in html:
        print("FAIL: private pattern in page:", priv); bad += 1
print("FAIL" if bad else "ALL OK", bad)
sys.exit(1 if bad else 0)

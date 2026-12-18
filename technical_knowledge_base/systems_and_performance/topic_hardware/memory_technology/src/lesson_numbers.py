"""lesson_numbers.py: every number lesson 3's Reading tab shows, from the course world and this page's runs.

  python3 -B lesson_numbers.py            (stdlib only; build.sh runs it first)

Reads ../../src/world/numbers.json (canonical bench numbers), ../../src/world/runs/memory.json (the sweep and the pointer
chase, point by point), ../../src/world/published.json (datacenter parts) and this page's runs/l3_{gran,l1,power}.json
(src/bench/m_l3.py). Writes out/l3_numbers.json and parts/22_js_l3_data.js (window.L3); the prose numbers are checked
against out/l3_numbers.json by check/check_l3.py.
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "../../src/world")


def rd(x, n=1):
    """Round half up at n decimals (exact decimals, so the page does not change with the Python version)."""
    if x is None:
        return None
    q = Decimal(1).scaleb(-n)
    v = Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    return float(v) if n > 0 else int(v)


def load(p):
    return json.load(open(p))


def main():
    N = load(os.path.join(WORLD, "numbers.json"))
    M = load(os.path.join(WORLD, "runs/memory.json"))
    P = load(os.path.join(WORLD, "published.json"))
    G = load(os.path.join(HERE, "runs/l3_gran.json"))
    L = load(os.path.join(HERE, "runs/l3_l1.json"))
    W = load(os.path.join(HERE, "runs/l3_power.json"))
    mem, ds = N["memory"], P["bench_datasheet"]
    o = {}

    # ---- the bench's levels (datasheet sizes; world latencies and bandwidths)
    sms = 170
    o["sizes"] = {"reg_kib_per_sm": 256, "l1_kib_per_sm": 128, "reg_mib_total": rd(sms * 256 / 1024, 2),
                  "l1_mib_total": rd(sms * 128 / 1024, 2), "l2_mib": 96, "dram_gb": 32, "dram_gib_usable": 31.4}
    onchip_mib = sms * 256 / 1024 + sms * 128 / 1024 + 96
    o["sizes"]["onchip_mib"] = rd(onchip_mib, 2)
    o["sizes"]["onchip_mb"] = rd(onchip_mib * 2 ** 20 / 1e6, 1)
    o["sizes"]["onchip_pct"] = rd(onchip_mib / (32 * 1024) * 100, 2)
    o["sizes"]["dram_over_onchip"] = rd(32 * 1024 / onchip_mib, 0)
    o["sizes"]["dram_bytes_e9"] = rd(32 * 2 ** 30 / 1e9, 1)  # DRAM chips come in powers of two: NVIDIA's "32 GB" is 32 GiB
    o["sizes"]["dram_over_l1s"] = rd(32 * 1024 / (sms * 128 / 1024), 0)
    lat = mem["latency_ns"]; cyc = mem["latency_cycles"]
    o["lat"] = {k: {"ns": rd(lat[k]["value"], 0), "ns_exact": lat[k]["value"],
                    "cycles": rd(cyc[k]["value"], 0), "mhz": lat[k]["sm_mhz"], "kib": lat[k]["sizes_kib"]} for k in ("l1", "l2", "dram")}
    o["lat"]["dram_over_l2"] = rd(lat["dram"]["value"] / lat["l2"]["value"], 1)
    o["lat"]["dram_over_l1"] = rd(lat["dram"]["value"] / lat["l1"]["value"], 0)
    o["lat"]["l2_over_l1"] = rd(lat["l2"]["value"] / lat["l1"]["value"], 1)
    o["chase"] = [[r["kib"], rd(r["ns_median"], 1), r["sm_mhz_median"]] for r in M["chase"]]
    ch = {r["kib"]: r for r in M["chase"]}
    o["chase_96kib_ns"] = rd(ch[96]["ns_median"], 0)
    o["chase_transition"] = {str(k): rd(ch[k]["ns_median"], 0) for k in (65536, 81920, 98304, 114688)}
    o["chase_mhz_range"] = [min(r["sm_mhz_median"] for r in M["chase"]), max(r["sm_mhz_median"] for r in M["chase"])]

    # ---- bandwidth: DRAM, the L2 sweep (world) and the L1 sweep (this page)
    d = mem["dram_read_gbps"]; c = mem["dram_copy_gbps"]
    o["dram"] = {"read_gbps": d["value"], "read_mhz": d["sm_mhz"], "copy_gbps": c["value"], "datasheet_gbps": 1792,
                 "read_frac": rd(d["value"] / 1792 * 100, 0), "copy_frac": rd(c["value"] / 1792 * 100, 0),
                 "bus_bits": 512, "gbps_per_pin": 28, "chips": 512 // 32, "gb_per_chip": 32 // (512 // 32)}
    o["dram"]["inflight_kb"] = rd(d["value"] * 1e9 * lat["dram"]["value"] * 1e-9 / 1e3, 0)
    o["dram"]["inflight_kb_per_sm"] = rd(d["value"] * 1e9 * lat["dram"]["value"] * 1e-9 / 1e3 / sms, 1)
    o["sweep"] = [[r["mib"], rd(r["gbps_median"], 0)] for r in M["sweep"]]
    sw = {r["mib"]: r for r in M["sweep"]}
    o["sweep_pts"] = {str(k): rd(sw[k]["gbps_median"], 0) for k in (1, 64, 88, 96, 104, 112, 120, 128, 256)}
    o["sweep_mhz_range"] = [min(r["telemetry"]["sm_mhz_median"] for r in M["sweep"]), max(r["telemetry"]["sm_mhz_median"] for r in M["sweep"])]
    o["sweep_l2_tbps"] = rd(mem["l2_plateau_gbps"]["value"] / 1000, 1)
    o["l2_gbps"] = mem["l2_plateau_gbps"]["value"]; o["dram_plateau_gbps"] = mem["dram_plateau_gbps"]["value"]
    o["l2_over_dram"] = rd(mem["l2_over_dram"]["value"], 1)
    rows = L["rows"]
    o["l1"] = [[r["kib_per_sm"], rd(r["total_mib"], 1), rd(r["gbps_median"], 0), r["telemetry"]["sm_mhz_median"]] for r in rows]
    plat = [r for r in rows if r["kib_per_sm"] <= 96]
    pg = sorted(r["gbps_median"] for r in plat)
    o["l1_plateau_tbps"] = rd(pg[len(pg) // 2] / 1000, 1)
    o["l1_plateau_range_tbps"] = [rd(pg[0] / 1000, 1), rd(pg[-1] / 1000, 1)]
    o["l1_plateau_mhz_range"] = [min(r["telemetry"]["sm_mhz_median"] for r in plat), max(r["telemetry"]["sm_mhz_median"] for r in plat)]
    l2r = [r for r in rows if 192 <= r["kib_per_sm"] <= 512]
    o["l1run_l2_tbps"] = [rd(min(r["gbps_median"] for r in l2r) / 1000, 2), rd(max(r["gbps_median"] for r in l2r) / 1000, 2)]
    o["l1run_dram_gbps"] = rd([r for r in rows if r["kib_per_sm"] == 1024][0]["gbps_median"], 0)
    o["l1run_power_range_w"] = [rd(min(r["telemetry"]["power_w_median"] for r in rows), 0), rd(max(r["telemetry"]["power_w_median"] for r in rows), 0)]
    o["l1_over_l2"] = rd(pg[len(pg) // 2] / mem["l2_plateau_gbps"]["value"], 1)
    o["l1_bytes_per_clock_sm"] = rd(pg[len(pg) // 2] * 1e9 / (sms * o["l1_plateau_mhz_range"][1] * 1e6), 0)

    # ---- granularity (this page): useful GB/s by block size, random and sequential
    gr = {}
    for r in G["rows"]:
        gr.setdefault(r["block_bytes"], {})[r["order"]] = r
    o["gran"] = [[b, rd(gr[b]["random"]["gbps_median"], 0 if gr[b]["random"]["gbps_median"] > 100 else 1),
                  rd(gr[b]["sequential"]["gbps_median"], 0)] for b in sorted(gr)]
    o["gran_access_g_per_s"] = {str(b): rd(gr[b]["random"]["gbps_median"] / b, 1) for b in sorted(gr)}
    seq = sorted(gr[b]["sequential"]["gbps_median"] for b in gr if b >= 64)
    o["gran_seq_gbps"] = rd(seq[len(seq) // 2], 0)
    o["gran_4b_ratio"] = rd(gr[4]["sequential"]["gbps_median"] / gr[4]["random"]["gbps_median"], 0)  # the same 4-byte pieces, in order against at random
    o["gran_mhz"] = sorted({r["telemetry"]["sm_mhz_median"] for r in G["rows"]})
    o["gran_power_range_w"] = [rd(min(r["telemetry"]["power_w_median"] for r in G["rows"]), 0), rd(max(r["telemetry"]["power_w_median"] for r in G["rows"]), 0)]
    o["gran_seq32_gbps"] = rd(gr[32]["sequential"]["gbps_median"], 0)
    o["gran_seq32_over_rand32"] = rd(gr[32]["sequential"]["gbps_median"] / gr[32]["random"]["gbps_median"], 1)
    o["gran_seq4_below_seq8up_pct"] = rd((1 - gr[4]["sequential"]["gbps_median"] / (sorted(gr[b]["sequential"]["gbps_median"] for b in gr if b >= 8)[len([b for b in gr if b >= 8]) // 2])) * 100, 1)
    o["gran_dram_bytes_if_line_gbps"] = rd(gr[4]["random"]["gbps_median"] / 4 * 128, 0)  # a 4-byte random read fetching a whole 128-byte line
    o["gran_dram_bytes_sector_gbps"] = rd(gr[32]["random"]["gbps_median"], 0)
    o["gran_power_last2_w"] = sorted({rd(gr[b][k]["telemetry"]["power_w_median"], 0) for b in (4,) for k in ("random", "sequential")})
    o["gran_64_check"] = rd(gr[4]["random"]["gbps_median"] / 4 * 64, 0)  # access rate at 4 B x 64 B

    # ---- energy (this page's power run): whole-board power over the last 4 s of 8 s runs
    e = {}
    for r in W["runs"]:
        w = r["last_4s"]
        e[r["level"]] = {"w": rd(w["power_w_median"], 0), "mhz": w["sm_mhz_median"], "temp": w["temp_c_max"],
                         "reasons": w["reasons"], "w_counter": rd(r["avg_w_energy_counter"], 0),
                         "gbps": rd(r["gbps"], 0) if r.get("gbps") else None, "tflops": rd(r["tflops"], 1) if r.get("tflops") else None,
                         "pj": rd(r.get("pj_per_byte_board") or r.get("pj_per_flop_board"), 1 if r["level"] == "matmul" else 0)}
    o["energy"] = e
    o["energy"]["dram_pj_per_bit"] = rd(e["dram"]["pj"] / 8, 0)
    o["energy"]["dram_over_flop"] = rd(W["runs"][0]["pj_per_byte_board"] / W["runs"][3]["pj_per_flop_board"], 0)
    o["energy"]["dram_over_l2"] = rd(e["dram"]["pj"] / e["l2"]["pj"], 1)
    o["energy"]["dram_over_l1"] = rd(e["dram"]["pj"] / e["l1"]["pj"], 0)

    o["energy"]["dram_pj_less_idle"] = rd((W["runs"][0]["last_4s"]["power_w_median"] - N["power"]["idle_w"]["value"]) / W["runs"][0]["gbps"] * 1e3, 0)
    # round 2: the run's own idle at working clocks (3 s window before the streams; median), subtracted for a lower bound
    iw = W["idle"]["power_w_median"]
    o["energy"]["idle_w_run"] = rd(iw, 0)
    o["energy"]["idle_mhz_run"] = W["idle"]["sm_mhz_median"]
    lo = {r["level"]: (r["last_4s"]["power_w_median"] - iw) / ((r["gbps"] * 1e9) if r.get("gbps") else (r["tflops"] * 1e12)) * 1e12 for r in W["runs"]}
    o["energy"]["pj_less_run_idle"] = {k: rd(v, 1 if v < 20 else 0) for k, v in lo.items()}
    o["energy"]["dram_pj_bit_less_run_idle"] = rd(lo["dram"] / 8, 0)
    o["energy"]["ratios_less_run_idle"] = {"l2": rd(lo["dram"] / lo["l2"], 1), "l1": rd(lo["dram"] / lo["l1"], 0), "flop": rd(lo["dram"] / lo["matmul"], 0)}
    l1r = W["runs"][2]
    o["energy"]["l1_trace_max_w"] = rd(max(t[2] for t in l1r["trace"]), 0)
    o["energy"]["token_j_less_run_idle"] = rd(988.065536e6 * lo["dram"] * 1e-12, 2)
    o["energy"]["token_j"] = rd(988.065536e6 * W["runs"][0]["pj_per_byte_board"] * 1e-12, 2)
    o["energy"]["dram_w_share_of_matmul"] = rd(e["dram"]["w"] / e["matmul"]["w"] * 100, 0)
    # ---- the token (world): weights live in DRAM
    t = N["token_qwen0_5b"]
    o["token"] = {"weights_mb": 988, "params": 494032768, "floor_ms": 0.59, "graph_ms": 2.40, "l2_ratio": rd(988e6 / (96 * 2 ** 20), 1),
                  "datasheet_floor_ms": rd(988.065536e6 / 1792e9 * 1e3, 2), "measured_floor_ms": rd(988.065536e6 / d["value"] / 1e6, 2),
                  "embed_row_bytes": 896 * 2, "graph_over_floor": rd(2.40 / (988.065536e6 / d["value"] / 1e6), 1)}

    # ---- published (datacenter parts)
    h, b2, ru, mi = P["h100_sxm"], P["b200"], P["rubin"], P["mi355x"]
    o["pub"] = {"h100_tbps": h["memory_bandwidth_tbps"], "h100_gb": 80, "h100_pin": rd(3350e9 * 8 / 5120 / 1e9, 2), "h100_stacks": 5,
                "b200_tbps": b2["memory_bandwidth_tbps"], "b200_gb": 180,
                "rubin_tbps": ru["hbm_bandwidth_tbps"], "rubin_tbps_orig": ru["hbm_bandwidth_tbps_original"], "rubin_gb": ru["hbm_gb"],
                "rubin_pin_8": rd(19.2e12 * 8 / (8 * 2048) / 1e9, 1), "rubin_over_bench": rd(19.2e12 / 1792e9, 1),
                "h100_over_bench": rd(3350 / 1792, 1), "mi355x_tbps": mi["memory_bandwidth_tbps"], "mi355x_gb": 288,
                "h100_onchip_mb": rd(2 * 132 * 256 * 1024 / 1e6 + 50, 0), "h100_onchip_pct": rd((2 * 132 * 256 * 1024 / 1e6 + 50) * 1e6 / (80 * 2 ** 30) * 100, 2),
                "h100_l2_mb": 50, "hbm2_pj_bit": 3.92, "gddr5_pj_bit": 14.0, "h100_mem_w": rd(3.35e12 * 8 * 3.92e-12, 0),
                "rubin_mem_w": rd(19.2e12 * 8 * 3.92e-12, 0), "horowitz_dram_pj": 640, "horowitz_fmul_pj": 3.7,
                "horowitz_ratio": rd(640 / 3.7, 0)}
    # GB202: transistors and the L2's bit cells (6 transistors per SRAM bit)
    o["gb202"] = {"transistors_b": ds["transistors_billion"], "die_mm2": ds["die_mm2"], "full_l2_mib": 128,
                  "l2_cell_transistors_b": rd(128 * 2 ** 20 * 8 * 6 / 1e9, 1),
                  "l2_cell_share_pct": rd(128 * 2 ** 20 * 8 * 6 / (ds["transistors_billion"] * 1e9) * 100, 0),
                  "dram_cells_b": rd(32 * 2 ** 30 * 8 / 1e9, 0), "sram_dram_over_gpu": rd(32 * 2 ** 30 * 8 * 6 / (ds["transistors_billion"] * 1e9), 0), "l2_96_cell_transistors_b": rd(96 * 2 ** 20 * 8 * 6 / 1e9, 1), "l2_96_share_pct": rd(96 * 2 ** 20 * 8 * 6 / (ds["transistors_billion"] * 1e9) * 100, 0), "dram_over_gpu_transistors": rd(32 * 2 ** 30 * 8 / (ds["transistors_billion"] * 1e9), 1)}

    json.dump(o, open(os.path.join(HERE, "out/l3_numbers.json"), "w"), indent=1)
    with open(os.path.join(HERE, "parts/22_js_l3_data.js"), "w") as f:
        f.write("// written by src/lesson_numbers.py from the course world and this page's runs; do not edit by hand\n")
        f.write("window.L3=" + json.dumps(o, separators=(",", ":")) + ";\n")
    print(json.dumps({k: o[k] for k in ("sizes", "lat", "dram", "l1_plateau_tbps", "l1_plateau_range_tbps", "l1_plateau_mhz_range",
                                         "l1run_l2_tbps", "l1run_dram_gbps", "gran_access_g_per_s", "gran_seq_gbps", "gran_4b_ratio",
                                         "energy", "token", "gb202", "l1_bytes_per_clock_sm", "l1_over_l2")}, indent=0))


if __name__ == "__main__":
    main()

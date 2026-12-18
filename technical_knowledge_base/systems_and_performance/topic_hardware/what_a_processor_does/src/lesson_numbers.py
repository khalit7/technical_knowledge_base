"""lesson_numbers.py: every number lesson 1 prints, from this page's runs (runs/cpu_fma.json, runs/gpu_fma.json) and the
course world's numbers.json. Writes parts/22_js_wp_data.js (window.WP, the figures' data; do not edit it by hand) and
out/lesson_numbers.json (the derived numbers, which check/check_numbers.py looks for in the built page).

  python3 -B lesson_numbers.py           # run by build.sh; standard library only
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "src", "world")


def rd(x, d=0):
    q = Decimal(1).scaleb(-d)
    return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def main():
    cpu = json.load(open(os.path.join(HERE, "runs", "cpu_fma.json")))["rows"]
    gpu = json.load(open(os.path.join(HERE, "runs", "gpu_fma.json")))["rows"]
    num = json.load(open(os.path.join(WORLD, "numbers.json")))

    def c(width, chains, threads=1):
        return next(r for r in cpu if r["width"] == width and r["chains"] == chains and r["threads"] == threads)

    def g(label):
        return next(r for r in gpu if r["label"] == label)

    # the chain sweeps (multiply-adds per clock), for section 4's chart
    sweep_cpu = [[r["chains"], rd(r["fmas_per_clock_per_core"], 2)] for r in cpu if r["width"] == 1 and r["threads"] == 1 and r["chains"] <= 12]
    sweep_cpu_v = [[r["chains"], rd(r["fmas_per_clock_per_core"], 2)] for r in cpu if r["width"] == 16 and r["threads"] == 1]
    sweep_gpu = [[r["chains"], rd(r["fmas_per_clock"] / 32, 3)] for r in gpu if r["label"].startswith("1 warp")]

    one_cpu, one_gpu = c(1, 1), g("1 warp, 1 chain")
    gpu_thread_rate = one_gpu["fmas_per_s"] / 32
    whole = g("whole GPU, sustained: 170 blocks of 4 warps, 8 chains")
    cores8 = c(16, 12, 8)
    lanes = 21760
    gpu_peak_clk = lanes * 2 * whole["sm_mhz"] / 1e6           # TFLOP/s at the clock held
    cpu8_peak_clk = 8 * 64 * cores8["core_mhz_median"] / 1e3   # GFLOP/s at the clock held
    cpu8_gflops = 2 * cores8["fmas_per_s_median"] / 1e9
    cpu_mm = num["cpu"]["fp32_8_threads_best"]
    cpu_bf16 = num["cpu"]["bf16_torch_onednn_8_threads_2048"]

    N = {
        # opening and section 7: one chain
        "cpu_chain_g": rd(one_cpu["fmas_per_s_median"] / 1e9, 2), "cpu_chain_mhz": rd(one_cpu["core_mhz_median"]),
        "cpu_chain_per_clock": rd(one_cpu["fmas_per_clock_per_core"], 2),
        "gpu_warp_chain_g": rd(one_gpu["fmas_per_s"] / 1e9, 1), "gpu_thread_g": rd(gpu_thread_rate / 1e9, 2),
        "gpu_chain_mhz": rd(one_gpu["sm_mhz"]), "gpu_clocks_per_step": rd(one_gpu["clocks_per_fma_per_chain"], 2),
        "chain_ratio": rd(one_cpu["fmas_per_s_median"] / gpu_thread_rate, 1),
        "clock_ratio": rd(one_cpu["core_mhz_median"] / one_gpu["sm_mhz"], 2),
        # section 5: the ladder (multiply-adds per clock)
        "cpu_scalar_10": rd(c(1, 10)["fmas_per_clock_per_core"], 2), "cpu_vec_1": rd(c(16, 1)["fmas_per_clock_per_core"], 2),
        "cpu_vec_10": rd(c(16, 10)["fmas_per_clock_per_core"], 2),
        "cpu_cores": {t: rd(c(16, 12, t)["fmas_per_clock_per_core"], 1) for t in (1, 2, 4, 8)},
        "cpu8_per_clock": rd(cores8["fmas_per_clock_per_core"] * 8, 0), "cpu8_mhz": rd(cores8["core_mhz_median"]),
        "cpu8_gflops": rd(cpu8_gflops), "cpu8_peak_clk": rd(cpu8_peak_clk), "cpu8_frac": rd(100 * cpu8_gflops / cpu8_peak_clk),
        "gpu_warp8": rd(g("1 warp, 8 chains")["fmas_per_clock"], 1), "gpu_warp4": rd(g("1 warp, 4 chains")["fmas_per_clock"], 1),
        "gpu_sm": rd(g("1 SM: 4 warps, 8 chains")["fmas_per_clock"], 1),
        "gpu_whole_per_clock": rd(whole["fmas_per_clock"]), "gpu_whole_mhz": rd(whole["sm_mhz"]),
        "gpu_whole_w": whole["telemetry"]["power_w_median"], "gpu_whole_tflops": rd(whole["tflops_median"], 1),
        "gpu_whole_peak_clk": rd(gpu_peak_clk, 1), "gpu_whole_frac": rd(100 * whole["tflops_median"] / gpu_peak_clk),
        "gpu_whole_lane_frac": rd(100 * whole["fmas_per_clock"] / lanes),
        "gpu_whole_s": rd(whole["s_per_call"]["median"] * whole["iters"] * whole["repeats"], 1),
        # section 6 and 7: peaks and the fair comparisons
        "gpu_peak_datasheet": rd(lanes * 2 * 2.407 / 1e3, 1),
        "cpu16_base": rd(16 * 64 * 4.3, 0), "cpu16_boost": rd(16 * 64 * 5.7, 0),
        "fma_ratio_8": rd(whole["tflops_median"] * 1e3 / cpu8_gflops, 1),
        "fma_ratio_16": rd(whole["tflops_median"] * 1e3 / (2 * cpu8_gflops), 1),
        "mm_cpu": cpu_mm["value"], "mm_cpu_mhz": cpu_mm["core_mhz"], "mm_cpu_peak_clk": rd(8 * 64 * cpu_mm["core_mhz"] / 1e3),
        "mm_cpu_frac": rd(100 * cpu_mm["value"] / (8 * 64 * cpu_mm["core_mhz"] / 1e3)),
        "mm_cpu_bf16": cpu_bf16["value"],
    }
    # the world's 8192 matmuls (fp32 lanes and bf16 tensor cores)
    f32, bf = num["matmul"]["fp32"]["8192"], num["matmul"]["bf16"]["8192"]
    N["mm_gpu_fp32"], N["mm_gpu_bf16"] = f32["value"], bf["value"]
    N["mm_gpu_fp32_mhz"], N["mm_gpu_fp32_frac"] = f32["sm_mhz"], rd(100 * f32["fraction_of_peak_at_clock"])
    N["mm_ratio_fp32"] = rd(f32["value"] * 1e3 / cpu_mm["value"], 1)
    N["mm_ratio_bf16"] = rd(bf["value"] * 1e3 / cpu_bf16["value"], 1)
    N["mm_ratio_mixed"] = rd(bf["value"] * 1e3 / cpu_mm["value"])

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(N, open(os.path.join(HERE, "out", "lesson_numbers.json"), "w"), indent=1)
    data = {"n": N, "sweep_cpu": sweep_cpu, "sweep_cpu_v": sweep_cpu_v, "sweep_gpu": sweep_gpu}
    open(os.path.join(HERE, "parts", "22_js_wp_data.js"), "w").write(
        "// written by src/lesson_numbers.py from runs/cpu_fma.json, runs/gpu_fma.json and the world's numbers.json; do not edit by hand\n"
        "window.WP=" + json.dumps(data, separators=(",", ":")) + ";\n")
    for k, v in N.items():
        print(k, v)


if __name__ == "__main__":
    main()

"""m_cpu.py: (b) the same matmul on the Ryzen 9 9950X, for lesson 1's CPU-against-GPU comparison. CPU only (no lock needed).

  nice -n 15 $P m_cpu.py      # about 2 minutes
Writes runs/cpu.json: square matmuls at sizes 256 to 4096 with 1, 2, 4 and 8 threads, each thread pinned to its own
physical core (logical CPUs 0 to 7, all on the first 8-core die; their SMT siblings 16 to 23 stay idle), 5 repeats,
median; the cores' clock read from /proc/cpuinfo during the repeats. Each configuration runs in its own process so the
BLAS thread count is fixed from the start. Three libraries, because the library matters as much as the chip:
  numpy fp32   numpy's OpenBLAS (SkylakeX AVX-512 kernels): the canonical CPU number;
  torch fp32   torch's MKL, which takes a slower path on this AMD CPU (about half of OpenBLAS here);
  torch bf16   torch's oneDNN with AVX-512 BF16 dot-product instructions.
The thread cap is 8 (resource-safety.md: at most 8 threads per job, at nice 15). The chip has 16 cores: a 16-core figure is
calculated from the 8-thread one, never measured, and says so.
Peak per core (published, AMD Zen 5 desktop: four 512-bit floating-point pipes, two of them FMA): 2 pipes x 16 fp32 lanes x
2 FLOPs (multiply and add) = 64 fp32 FLOPs per clock; bf16 dot products (VDPBF16PS) do twice the pairs: 128 FLOPs per clock.
"""
import json, os, statistics, subprocess, sys, time

CORES = [0, 1, 2, 3, 4, 5, 6, 7]
PEAK_PER_CLOCK = {"fp32": 64, "bf16": 128}


def mhz(cpus):
    v, cur = {}, None
    for line in open("/proc/cpuinfo"):
        if line.startswith("processor"):
            cur = int(line.split(":")[1])
        elif line.startswith("cpu MHz") and cur in cpus:
            v[cur] = float(line.split(":")[1])
    return statistics.median(v.values()) if v else None


def one(lib, dt, n, threads):
    """Runs in a child process with the thread count set in its environment."""
    cpus = set(CORES[:threads])
    os.sched_setaffinity(0, cpus)
    if lib == "numpy":
        import numpy as np
        rng = np.random.default_rng(0)
        a, b = rng.standard_normal((n, n), dtype=np.float32), rng.standard_normal((n, n), dtype=np.float32)
        f = lambda: a @ b
    else:
        import torch
        torch.set_num_threads(threads)
        g = torch.Generator().manual_seed(0)
        t = torch.float32 if dt == "fp32" else torch.bfloat16
        a, b = torch.randn(n, n, generator=g).to(t), torch.randn(n, n, generator=g).to(t)
        f = lambda: a @ b
    for _ in range(2):
        f()
    t0 = time.perf_counter(); f(); first = time.perf_counter() - t0
    iters = max(1, int(0.4 / max(first, 1e-6)))
    ts, clk = [], []
    for _ in range(5):
        t0 = time.perf_counter()
        for _ in range(iters):
            f()
        ts.append((time.perf_counter() - t0) / iters)
        clk.append(mhz(cpus))
    return {"ts": ts, "clk": clk, "iters": iters}


def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bench as W
    rows = []
    configs = []
    for lib, dt in (("numpy", "fp32"), ("torch", "fp32"), ("torch", "bf16")):
        for n in (256, 512, 1024, 2048, 4096):
            for th in (1, 2, 4, 8):
                if lib != "numpy" and th in (2, 4):
                    continue
                if n == 4096 and th == 1 and lib == "torch":
                    continue
                configs.append((lib, dt, n, th))
    for lib, dt, n, th in configs:
        env = dict(os.environ, OMP_NUM_THREADS=str(th), OPENBLAS_NUM_THREADS=str(th), MKL_NUM_THREADS=str(th))
        p = subprocess.run([sys.executable, __file__, "--one", lib, dt, str(n), str(th)], env=env, capture_output=True, text=True)
        if p.returncode:
            print(p.stderr); raise SystemExit(1)
        r = json.loads(p.stdout.strip().splitlines()[-1])
        st = W.stats(r["ts"])
        c = statistics.median(r["clk"])
        fl = 2 * n ** 3
        row = {"lib": lib, "dtype": dt, "n": n, "threads": th, "iters": r["iters"], "s_per_call": st,
               "gflops_median": fl / st["median"] / 1e9, "gflops_all": [fl / x / 1e9 for x in r["ts"]], "core_mhz_median": c,
               "peak_gflops_at_clock": th * PEAK_PER_CLOCK[dt] * c / 1e3,
               "flops_per_clock_per_core": fl / st["median"] / (th * c * 1e6)}
        rows.append(row)
        W.log(f"{lib:5s} {dt} n={n:5d} threads={th} {row['gflops_median']:7.0f} GFLOP/s at {c:.0f} MHz "
              f"= {row['flops_per_clock_per_core']:.1f} FLOPs per clock per core (peak {PEAK_PER_CLOCK[dt]})")
    env = W.environment()
    env["cpu"] = "AMD Ryzen 9 9950X, 16 cores / 32 threads (two 8-core dies), one NUMA node"
    import numpy, torch
    env["numpy"] = numpy.__version__
    env["blas"] = {"numpy": "scipy-openblas 0.3.34 (DYNAMIC_ARCH, SkylakeX kernels)", "torch_fp32": "MKL", "torch_bf16": "oneDNN v3.13.3"}
    W.save("cpu", {"what": "CPU matmul on the 9950X, threads pinned one per physical core, at most 8; FLOPs = 2 n^3",
                   "peak_flops_per_clock_per_core": PEAK_PER_CLOCK, "cores_pinned": CORES, "rows": rows}, env=env)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        print(json.dumps(one(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))))
    else:
        main()

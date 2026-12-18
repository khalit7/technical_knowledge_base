"""m_l4.py: lesson 4's own measurements on the bench (GPU 0), with the course world's harness (../../src/world/bench.py).

  P=~/kb_data/hardware/venv/bin/python
  sh ../../../src/world/gpu.sh rf-l4 $P m_l4.py [rows|l2|add|fuse|all]       # about 4 minutes for all
Writes ../runs/l4_<part>.json (this page's src/runs/, not the world's runs/):
  rows:  the world's bf16 roofline family again, (rows x 8192) @ (8192 x 8192), with more rows near the bend and longer timed
         windows (0.5 s a repeat, so each point's power is a power reading, not the lagging sample), then a second pass with
         the PyTorch profiler that records which cuBLAS kernel each row count gets (to explain the 16-row outlier).
  l2:    the same at 1 row with a 4096 x 4096 weight (32 MiB, fits in the 96 MiB L2) against the 8192 x 8192 one (128 MiB):
         a roof per memory level.
  add:   c = a + b in bf16, from 2^10 to 2^28 elements: eager (one launch per call, timed back to back) against the same adds
         replayed from one CUDA graph (20 adds per replay): the overhead floor under every kernel.
  fuse:  out = x + relu(h + bias) in bf16 on 2^26 elements (128 MiB a tensor) and on 896 elements (the 0.5B guest's width):
         three eager kernels against one fused Triton kernel.
FLOPs and bytes are counted by hand (minimum DRAM traffic: every input read once, every output written once).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../src/world"))
import torch  # noqa: E402
import triton  # noqa: E402
import triton.language as tl  # noqa: E402

import bench as W  # noqa: E402

W.RUNS = os.path.join(HERE, "../runs")  # this page's runs folder; the world's files are not touched


def kernel_names(fn, n=3):
    """Names and GPU times (us) of the CUDA kernels one call of fn launches (PyTorch profiler, n calls, last one kept)."""
    from torch.profiler import profile, ProfilerActivity
    for _ in range(3):
        fn()
    W.sync()
    with profile(activities=[ProfilerActivity.CUDA]) as prof:
        for _ in range(n):
            fn()
        W.sync()
    ev = [e for e in prof.events() if e.device_type.name == "CUDA"]
    per = len(ev) // n if n else 0
    last = ev[-per:] if per else []
    return [{"name": e.name[:160], "us": round(e.device_time_total, 2)} for e in last]


def part_rows(dev, g, tel):
    K = N = 8192
    Wt = torch.randn(K, N, device=dev, dtype=torch.bfloat16, generator=g)
    pts = []
    for m in (1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160, 192, 256, 320, 384, 512, 768, 1024, 2048, 4096, 8192):
        X = torch.randn(m, K, device=dev, dtype=torch.bfloat16, generator=g)
        fl, by = 2 * m * K * N, 2 * (m * K + K * N + m * N)
        r = W.measure(lambda: X @ Wt, flops=fl, nbytes=by, telemetry=tel, target_s=0.5, m_rows=m, ai=fl / by)
        pts.append(r)
        t = r["telemetry"]
        W.log(f"rows {m:5d} AI {fl / by:7.1f} {r['tflops_median']:7.2f} TFLOP/s {r['gbps_median']:6.0f} GB/s "
              f"{r['us_median']:8.1f} us {t['sm_mhz_median']:.0f} MHz {t['power_w_median']} W ({t.get('power_source')})")
        del X
    # second pass: which kernels each row count gets (after all timing: the profiler slows later eager work)
    for r in pts:
        m = r["m_rows"]
        X = torch.randn(m, K, device=dev, dtype=torch.bfloat16, generator=g)
        r["kernels"] = kernel_names(lambda: X @ Wt)
        del X
    del Wt
    torch.cuda.empty_cache()
    return {"shape": "(rows x 8192) @ (8192 x 8192), bf16, torch a @ b (cuBLAS)", "points": pts}


def part_l2(dev, g, tel):
    out = []
    for n in (8192, 4096, 2048):
        Wt = torch.randn(n, n, device=dev, dtype=torch.bfloat16, generator=g)
        X = torch.randn(1, n, device=dev, dtype=torch.bfloat16, generator=g)
        fl, by = 2 * n * n, 2 * (n + n * n + n)
        r = W.measure(lambda: X @ Wt, flops=fl, nbytes=by, telemetry=tel, target_s=0.5, weight_n=n,
                      weight_mib=n * n * 2 / 2**20, ai=fl / by)
        r["kernels"] = None
        out.append(r)
        W.log(f"1 row, weight {n} ({n * n * 2 / 2**20:.0f} MiB): {r['us_median']:.2f} us {r['gbps_median']:.0f} GB/s "
              f"{r['telemetry']['sm_mhz_median']:.0f} MHz")
        del Wt, X
    for r in out:
        n = r["weight_n"]
        Wt = torch.randn(n, n, device=dev, dtype=torch.bfloat16, generator=g)
        X = torch.randn(1, n, device=dev, dtype=torch.bfloat16, generator=g)
        r["kernels"] = kernel_names(lambda: X @ Wt)
        del Wt, X
    torch.cuda.empty_cache()
    return {"what": "one row times an n x n bf16 weight, repeated back to back: the weight stays in L2 when it fits", "points": out}


def part_add(dev, g, tel, exps=range(10, 29)):
    REP = 20
    pts = []
    for e in exps:
        n = 2 ** e
        a = torch.randn(n, device=dev, dtype=torch.bfloat16, generator=g)
        b = torch.randn(n, device=dev, dtype=torch.bfloat16, generator=g)
        c = torch.empty_like(a)
        fl, by = n, 6 * n
        re = W.measure(lambda: torch.add(a, b, out=c), flops=fl, nbytes=by, telemetry=tel, mode="eager", elements=n)
        s = torch.cuda.Stream()
        s.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(s):
            for _ in range(3):
                torch.add(a, b, out=c)
        torch.cuda.current_stream().wait_stream(s)
        G = torch.cuda.CUDAGraph()
        with torch.cuda.graph(G):
            for _ in range(REP):
                torch.add(a, b, out=c)
        for _ in range(50):
            G.replay()
        rg = W.measure(lambda: G.replay(), flops=fl * REP, nbytes=by * REP, telemetry=tel, mode="graph", elements=n,
                       adds_per_replay=REP)
        rg["us_per_add"] = rg["us_median"] / REP
        pts += [re, rg]
        W.log(f"add 2^{e}: eager {re['us_median']:.2f} us/call {re['gbps_median']:.0f} GB/s; graph {rg['us_per_add']:.2f} us/add "
              f"{rg['gbps_median']:.0f} GB/s ({re['telemetry']['sm_mhz_median']:.0f} MHz)")
        del a, b, c, G
    torch.cuda.empty_cache()
    return {"what": "c = a + b, bf16, counted as 1 FLOP and 6 bytes per element; eager calls back to back, and 20 adds "
                    "captured in one CUDA graph (time per add = replay / 20)", "points": pts}


@triton.jit
def fused_kernel(x, h, bias, out, n, width, BLOCK: tl.constexpr):
    o = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    m = o < n
    hv = tl.load(h + o, mask=m).to(tl.float32)
    bv = tl.load(bias + (o % width), mask=m).to(tl.float32)
    xv = tl.load(x + o, mask=m).to(tl.float32)
    t = tl.maximum((hv + bv).to(tl.bfloat16).to(tl.float32), 0.0)   # round h + bias to bf16 as the unfused kernel stores it
    tl.store(out + o, (xv + t).to(tl.bfloat16), mask=m)


def part_fuse(dev, g, tel):
    res = []
    for rows, width in ((65536, 1024), (1, 896)):
        n = rows * width
        x = torch.randn(rows, width, device=dev, dtype=torch.bfloat16, generator=g)
        h = torch.randn(rows, width, device=dev, dtype=torch.bfloat16, generator=g)
        bias = torch.randn(width, device=dev, dtype=torch.bfloat16, generator=g)
        out = torch.empty_like(x)
        t1 = torch.empty_like(x)
        t2 = torch.empty_like(x)

        def unfused():
            torch.add(h, bias, out=t1)        # read h (and the small bias), write t1
            torch.clamp(t1, min=0, out=t2)    # relu: read t1, write t2
            torch.add(x, t2, out=out)         # read x and t2, write out

        BLOCK = 1024

        def fused():
            fused_kernel[(triton.cdiv(n, BLOCK),)](x, h, bias, out, n, width, BLOCK=BLOCK)

        fused()
        unfused()
        ref = out.clone()
        fused()
        ok = torch.equal(ref, out)
        fl = 3 * n
        by_un, by_f = 2 * (2 + 2 + 3) * n, 2 * 3 * n
        ru = W.measure(unfused, flops=fl, nbytes=by_un, telemetry=tel, version="unfused (3 eager kernels)", elements=n)
        rf = W.measure(fused, flops=fl, nbytes=by_f, telemetry=tel, version="fused (1 Triton kernel)", elements=n)
        # the same two versions replayed from CUDA graphs (10 calls per replay): no Python launch cost
        graphs = {}
        for name, fn in (("unfused", unfused), ("fused", fused)):
            s = torch.cuda.Stream()
            s.wait_stream(torch.cuda.current_stream())
            with torch.cuda.stream(s):
                for _ in range(3):
                    fn()
            torch.cuda.current_stream().wait_stream(s)
            G = torch.cuda.CUDAGraph()
            with torch.cuda.graph(G):
                for _ in range(10):
                    fn()
            for _ in range(50):
                G.replay()
            r = W.measure(lambda: G.replay(), flops=fl * 10, nbytes=(by_un if name == "unfused" else by_f) * 10, telemetry=tel,
                          version=name + " in a CUDA graph (10 calls per replay)", elements=n)
            r["us_per_call"] = r["us_median"] / 10
            graphs[name] = r
            del G
        ru["kernels"] = kernel_names(unfused)
        rf["kernels"] = kernel_names(fused)
        res.append({"rows": rows, "width": width, "elements": n, "same_result": ok, "unfused": ru, "fused": rf,
                    "unfused_graph": graphs["unfused"], "fused_graph": graphs["fused"]})
        W.log(f"fuse {rows} x {width}: unfused {ru['us_median']:.2f} us ({ru['gbps_median']:.0f} GB/s counted), fused "
              f"{rf['us_median']:.2f} us ({rf['gbps_median']:.0f} GB/s), same result {ok}; in graphs "
              f"{graphs['unfused']['us_per_call']:.2f} and {graphs['fused']['us_per_call']:.2f} us")
        del x, h, bias, out, t1, t2
    torch.cuda.empty_cache()
    return {"what": "out = x + relu(h + bias), bf16: 3 FLOPs per element; unfused reads and writes 7 tensors' worth (14 bytes per "
                    "element), fused 3 (6 bytes)", "cases": res}


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready()
    W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    W.spin_up()
    g = torch.Generator(device=dev).manual_seed(0)
    # add24: the 2^24-element addition alone, rerun after review round 1 (its graph point in l4_add.json ran at 1,447 MHz)
    parts = {"rows": part_rows, "l2": part_l2, "add": part_add, "fuse": part_fuse,
             "add24": lambda dev, g, tel: part_add(dev, g, tel, exps=[23, 24, 25])}
    env = W.environment()
    for name, f in parts.items():
        if which not in ("all", name) or (which == "all" and name == "add24"):
            continue
        with W.Telemetry() as tel:
            data = f(dev, g, tel)
        W.save("l4_" + name, data, env)


if __name__ == "__main__":
    main()

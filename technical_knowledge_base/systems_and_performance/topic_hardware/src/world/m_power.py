"""m_power.py: (f) power, clocks and heat on GPU 0 (no root: we observe the 600 W cap, we cannot move it).

  sh gpu.sh hw-world $P m_power.py             # about 2 minutes
Writes runs/power.json:
  idle:      3 s of samples with nothing running;
  sustained: the 8192 bf16 matmul run back to back for 20 s on random data: every 50 ms the SM clock, power, temperature and
             throttle reasons (0x4 = the software power cap), and the throughput of each half-second chunk;
  data:      the same matmul for 8 s on zeros, then 8 s on random normal data (and zeros again), each from a GPU cooled to
             45 C or below: the steady-state power, clock and TFLOP/s of the last 4 s. Same FLOPs, different bits switching;
  token:     joules per token of the Qwen2.5-0.5B decode step (graph-replayed, batch 1 and 64; eager at batch 1), each run for
             8 s, energy from the GPU's energy counter (NVML, millijoules) divided by tokens produced.
"""
import time

import torch

import bench as W
import token_lib as T

N = 8192


def run_for(fn, seconds, tel, chunk=10, flops=None):
    """Call fn in chunks for `seconds`; returns per-chunk rows [t, TFLOP/s] and the energy counter delta."""
    rows, t0 = [], time.time()
    e0 = W.energy_mj()  # the counter is read only here and at the end: polling it makes it under-count
    calls = 0
    while time.time() - t0 < seconds:
        s = time.time()
        for _ in range(chunk):
            fn()
        W.sync(); calls += chunk
        if flops:
            rows.append([round(time.time() - t0, 3), chunk * flops / (time.time() - s) / 1e12])
    t1 = time.time()
    e1 = W.energy_mj()
    return {"rows": rows, "calls": calls, "seconds": t1 - t0, "joules": (e1 - e0) / 1e3, "t0": t0, "t1": t1}


def steady(tel, r, last=4.0):
    w = tel.window(r["t1"] - last, r["t1"])
    tf = [x[1] for x in r["rows"] if x[0] >= r["seconds"] - last]
    w["tflops_median"] = sorted(tf)[len(tf) // 2] if tf else None
    w["avg_w_from_energy"] = r["joules"] / r["seconds"]
    return w


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    g = torch.Generator(device=dev).manual_seed(0)
    res = {"what": "GPU 0 power, clocks and heat; power limit fixed at the board's 600 W (changing it needs root)"}
    with W.Telemetry(period=0.05) as tel:
        time.sleep(15)  # let the clocks and power settle to idle after the previous job
        res["idle"] = tel.window(time.time() - 3, time.time())
        W.log("idle", res["idle"])

        W.cool(45)
        a = torch.randn(N, N, device=dev, dtype=torch.bfloat16, generator=g)
        b = torch.randn(N, N, device=dev, dtype=torch.bfloat16, generator=g)
        ts = time.time()
        r = run_for(lambda: a @ b, 20, tel, chunk=10, flops=2 * N ** 3)
        tr = tel.trace(t0=ts)
        res["sustained"] = {"what": "8192 bf16 matmul back to back for 20 s, random data", "chunks": r["rows"],
                            "trace_cols": ["t_s", "sm_mhz", "power_w", "temp_c", "reasons_mask"], "trace": tr,
                            "first_2s": tel.window(r["t0"], r["t0"] + 2), "last_4s": steady(tel, r), "joules": r["joules"],
                            "seconds": r["seconds"]}
        W.log("sustained first 2 s", res["sustained"]["first_2s"])
        W.log("sustained last 4 s", res["sustained"]["last_4s"])

        data = []
        for kind in ("zeros", "random", "zeros"):
            W.cool(45)
            if kind == "zeros":
                x, y = torch.zeros(N, N, device=dev, dtype=torch.bfloat16), torch.zeros(N, N, device=dev, dtype=torch.bfloat16)
            else:
                x, y = a, b
            r = run_for(lambda: x @ y, 8, tel, chunk=10, flops=2 * N ** 3)
            s = steady(tel, r); s["data"] = kind
            data.append(s)
            W.log(f"data {kind}: {s['tflops_median']:.0f} TFLOP/s at {s['sm_mhz_median']:.0f} MHz, {s['power_w_median']:.0f} W, reasons {s['reasons']}")
        res["data"] = data
        del a, b, x, y; torch.cuda.empty_cache()

        q = T.load("qwen0.5b")
        tok = []
        for b_, mode in ((1, "graph"), (64, "graph"), (1, "eager")):
            st = T.Step(q, b_)
            if mode == "graph":
                st.capture(); fn = st.graph
            else:
                fn = st.eager
            W.cool(45)
            r = run_for(fn, 8, tel, chunk=20)
            s = steady(tel, r)
            tokens = r["calls"] * b_
            row = {"batch": b_, "mode": mode, "steps": r["calls"], "tokens": tokens, "seconds": r["seconds"], "joules": r["joules"],
                   "joules_per_token": r["joules"] / tokens, "tokens_per_s": tokens / r["seconds"], "steady": s}
            tok.append(row)
            W.log(f"token batch {b_} {mode}: {row['joules_per_token'] * 1e3:.2f} mJ per token, {row['tokens_per_s']:.0f} tokens/s, "
                  f"{r['joules'] / r['seconds']:.0f} W average")
            del st; torch.cuda.empty_cache()
        res["token"] = tok
    W.save("power", res)


if __name__ == "__main__":
    main()

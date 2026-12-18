"""m_token.py: (e) the token. One decode step and one prefill of a guest model on GPU 0, eager and under a CUDA graph.

  sh gpu.sh hw-world $P m_token.py qwen0.5b      # about 1.5 minutes
  sh gpu.sh hw-world $P m_token.py qwen7b        # about 2 minutes (15 GB of weights)
  sh gpu.sh hw-world $P m_token.py launch        # about 10 s: the cost of one kernel launch, eager and in a graph
  sh gpu.sh hw-world $P m_token.py qwen0.5b --old-order --out=DIR   # control: the old order (profiler before graph timing)
Writes runs/token_<model>.json (or runs/launch.json):
  model:   parameters, weight bytes (tied embeddings once), layer shapes, KV-cache bytes per token;
  decode:  for batch 1 to 64: the step's time eager and graph-replayed (5 repeats each), tokens per second (batch / step),
           the bytes a step must read (all weights + the static cache of 160 positions per sequence), energy per step;
  profile: for each batch, eager: the number of GPU kernels in one step, their summed time (GPU-busy time; one stream, so
           kernels do not overlap) and that time by category (matmul, attention, elementwise and norms, copies);
  prefill: 128 prompt tokens per sequence for batch 1, 8 and 64, logits for the last position only; tokens per second.
The memory floor (bytes / measured DRAM read bandwidth) is computed by build_numbers.py from this file and runs/memory.json.
"""
import sys

import torch

import bench as W
import token_lib as T
from build_numbers import decode_bytes  # the bytes a decode step must read (one definition)


def launch():
    dev = W.setup_torch()
    x = torch.zeros(1, device=dev)
    n = 1000

    def many():
        for _ in range(n):
            x.add_(1)
    with W.Telemetry() as tel:
        eager = W.measure(many, iters=1, telemetry=tel, what=f"{n} tiny kernels (x.add_(1) on one float), launched eagerly")
        s = torch.cuda.Stream(); s.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(s):
            many()
        torch.cuda.current_stream().wait_stream(s)
        g = torch.cuda.CUDAGraph()
        with torch.cuda.graph(g):
            many()
        graph = W.measure(g.replay, iters=1, telemetry=tel, what=f"the same {n} kernels replayed as one CUDA graph")
        prof = T.profile_kernels(lambda: x.add_(1))
    r = {"what": "launch overhead: the same 1,000 tiny kernels, eager and as a CUDA graph", "kernels": n,
         "eager": eager, "graph": graph, "us_per_kernel_eager": eager["us_median"] / n, "us_per_kernel_graph": graph["us_median"] / n,
         "one_kernel_gpu_us": prof["kernel_us"]}
    W.log(f"launch: eager {r['us_per_kernel_eager']:.2f} us per kernel, graph {r['us_per_kernel_graph']:.2f} us, kernel itself {prof['kernel_us']:.2f} us")
    W.save("launch", r)


def settle_graph(st, max_s=12.0, chunk=100):
    """Replay a freshly captured graph until it settles. On the bench a new graph of the 0.5B guest first replays about 5%
    (batch 1: 2.52 ms) to 15% (batch 64: 3.25 ms) slower, then drops to its steady time (2.40, 2.83 ms) after 0.5 to 7 s of
    replays and stays there (probe of 2026-12-18; cause not known: clocks, power and the kernels' own times are the same).
    Stops once a chunk is 3% faster than the first and the next agrees within 1%, or after max_s. Returns what it saw."""
    import time
    t0, first, prev, ms = time.time(), None, None, None
    while time.time() - t0 < max_s:
        s, e = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        s.record()
        for _ in range(chunk):
            st.graph()
        e.record(); e.synchronize()
        ms = s.elapsed_time(e) / chunk
        if first is None:
            first = ms
        elif prev is not None and ms < 0.97 * first and abs(ms - prev) <= 0.01 * prev:
            return {"first_ms": first, "settled_ms": ms, "seconds": time.time() - t0, "settled": True}
        prev = ms
    return {"first_ms": first, "settled_ms": ms, "seconds": time.time() - t0, "settled": False}


def main(name, old_order=False, out=None):
    """Timing first, profiling after: every decode and prefill measurement is taken before the PyTorch profiler runs in this
    process. Profiling first left the eager steps and the batch-1 prefill slower for the rest of the process (eager batch 2
    to 64: 7.5 to 7.9 ms against 5.7 to 6.0; prefill batch 1: 6.4 against 4.9 ms). The graphed step's 2.55 against 2.40 ms
    was not the profiler but a freshly captured graph's slow first seconds: each graph is replayed until it settles
    (settle_graph) before it is timed. old_order=True reproduces the old interleaving (profile each batch's eager step
    before timing its graph) as a control; it saves to `out`, never to runs/."""
    W.require_lock()
    if name == "launch":
        return launch()
    if old_order and not out:
        raise SystemExit("--old-order is a control: give --out=DIR (it never writes runs/)")
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    q = T.load(name)
    d = T.describe(q)
    W.spin_up()
    W.log(name, d, "old order (control)" if old_order else "timing before profiling")
    batches = [1, 2, 4, 8, 16, 32, 64]
    res = {"what": f"one decode step and one prefill of {T.MODELS[name]['repo']} on GPU 0", "model": d,
           "source": T.MODELS[name], "prompt_tokens": T.PROMPT, "cache_len": T.CACHE_LEN,
           "order": ("old (control): per batch, eager timed, eager profiled, graph timed, graph profiled" if old_order else
                     "all timings (decode for every batch, then prefill) before any profiling, each graph replayed until it settles "
                     "before it is timed; profiles in a second pass"),
           "decode": [], "prefill": []}
    with W.Telemetry() as tel:
        # pass 1: timings
        for b in batches:
            st = T.Step(q, b)
            e = W.measure(st.eager, telemetry=tel, target_s=0.3, batch=b, mode="eager")
            row = {"batch": b, "eager": e}
            if old_order:
                row["profile_eager"] = T.profile_kernels(st.eager)
            st.capture()
            warm = settle_graph(st)
            gr = W.measure(st.graph, telemetry=tel, target_s=0.3, batch=b, mode="graph")
            gr["settle"] = warm
            if old_order:
                row["profile_graph"] = T.profile_kernels(st.graph)
            row.update({"graph": gr, "bytes_read": sum(decode_bytes(d, b, T.CACHE_LEN)),  # an untied input table: only its looked-up rows
                        "tokens_per_s_eager": b / e["s_per_call"]["median"], "tokens_per_s_graph": b / gr["s_per_call"]["median"]})
            if b in (1, 64):
                ds = T.DefaultStep(q, b)
                row["eager_default_cache"] = W.measure(ds.eager, telemetry=tel, target_s=0.3, batch=b,
                                                       mode="eager, transformers default DynamicCache")
                if old_order:
                    row["profile_eager_default_cache"] = T.profile_kernels(ds.eager)
                del ds
            if gr.get("energy", {}).get("joules_per_call") is not None:
                row["joules_per_token_graph"] = gr["energy"]["joules_per_call"] / b
            res["decode"].append(row)
            W.log(f"decode batch {b:3d}: eager {e['us_median'] / 1e3:6.3f} ms, graph {gr['us_median'] / 1e3:6.3f} ms, "
                  f"{gr['telemetry']['sm_mhz_median']:.0f} MHz {gr['telemetry']['power_w_median']:.0f} W "
                  f"(graph settled from {warm['first_ms']:.3f} ms after {warm['seconds']:.1f} s: {warm['settled']})")
            del st; torch.cuda.empty_cache()
        for b in (1, 8, 64):
            pf = T.Prefill(q, b)
            r = W.measure(pf.run, telemetry=tel, target_s=0.3, batch=b)
            r["tokens"] = b * T.PROMPT
            r["tokens_per_s"] = b * T.PROMPT / r["s_per_call"]["median"]
            # matmul FLOPs: every non-embedding weight once per token, the output layer once per sequence (last position
            # only); attention scores and softmax left out (small at 128 tokens)
            r["flops_matmul"] = 2 * d["body_params"] * b * T.PROMPT + 2 * d["output_layer_params"] * b
            r["tflops_matmul"] = r["flops_matmul"] / r["s_per_call"]["median"] / 1e12
            res["prefill"].append(r)
            W.log(f"prefill batch {b}: {r['us_median'] / 1e3:.2f} ms, {r['tokens_per_s']:.0f} tokens/s, ~{r['tflops_matmul']:.0f} TFLOP/s of matmul")
            del pf; torch.cuda.empty_cache()
    # pass 2: kernel profiles (fresh steps doing identical work; nothing is timed after this)
    if not old_order:
        for row in res["decode"]:
            b = row["batch"]
            st = T.Step(q, b)
            row["profile_eager"] = T.profile_kernels(st.eager)
            st.capture()
            row["profile_graph"] = T.profile_kernels(st.graph)
            if b in (1, 64):
                ds = T.DefaultStep(q, b)
                row["profile_eager_default_cache"] = T.profile_kernels(ds.eager)
                del ds
            del st; torch.cuda.empty_cache()
    for row in res["decode"]:
        p, gp = row["profile_eager"], row["profile_graph"]
        W.log(f"profile batch {row['batch']:3d}: eager {p['kernels']} kernels {p['kernel_us'] / 1e3:.3f} ms GPU, "
              f"graph {gp['kernels']} / {gp['kernel_us'] / 1e3:.3f} ms")
    if out:
        W.RUNS = out
    W.save("token_" + name + ("_oldorder" if old_order else ""), res)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = [x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--out=")]
    main(a[0] if a else "qwen0.5b", old_order="--old-order" in sys.argv, out=o[0] if o else None)

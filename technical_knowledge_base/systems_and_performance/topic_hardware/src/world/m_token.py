"""m_token.py: (e) the token. One decode step and one prefill of a guest model on GPU 0, eager and under a CUDA graph.

  sh gpu.sh hw-world $P m_token.py qwen0.5b      # about 1.5 minutes
  sh gpu.sh hw-world $P m_token.py qwen7b        # about 2 minutes (15 GB of weights)
  sh gpu.sh hw-world $P m_token.py launch        # about 10 s: the cost of one kernel launch, eager and in a graph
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


def main(name):
    W.require_lock()
    if name == "launch":
        return launch()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready(); W.log(msg)
    if not ok:
        raise SystemExit("GPU busy")
    q = T.load(name)
    d = T.describe(q)
    W.spin_up()
    W.log(name, d)
    batches = [1, 2, 4, 8, 16, 32, 64]
    res = {"what": f"one decode step and one prefill of {T.MODELS[name]['repo']} on GPU 0", "model": d,
           "source": T.MODELS[name], "prompt_tokens": T.PROMPT, "cache_len": T.CACHE_LEN, "decode": [], "prefill": []}
    with W.Telemetry() as tel:
        for b in batches:
            st = T.Step(q, b)
            e = W.measure(st.eager, telemetry=tel, target_s=0.3, batch=b, mode="eager")
            prof = T.profile_kernels(st.eager)
            st.capture()
            gr = W.measure(st.graph, telemetry=tel, target_s=0.3, batch=b, mode="graph")
            gprof = T.profile_kernels(st.graph)
            bytes_read = d["weight_bytes"] + b * T.CACHE_LEN * d["kv_bytes_per_token"]
            row = {"batch": b, "eager": e, "graph": gr, "profile_eager": prof, "profile_graph": gprof, "bytes_read": bytes_read,
                   "tokens_per_s_eager": b / e["s_per_call"]["median"], "tokens_per_s_graph": b / gr["s_per_call"]["median"]}
            if b in (1, 64):
                ds = T.DefaultStep(q, b)
                de = W.measure(ds.eager, telemetry=tel, target_s=0.3, batch=b, mode="eager, transformers default DynamicCache")
                row["eager_default_cache"] = de
                row["profile_eager_default_cache"] = T.profile_kernels(ds.eager)
                W.log(f"  default-cache eager batch {b}: {de['us_median'] / 1e3:.3f} ms, {row['profile_eager_default_cache']['kernels']} kernels")
                del ds
            if "energy" in gr:
                row["joules_per_token_graph"] = gr["energy"]["joules_per_call"] / b
            res["decode"].append(row)
            W.log(f"decode batch {b:3d}: eager {e['us_median'] / 1e3:6.3f} ms, graph {gr['us_median'] / 1e3:6.3f} ms, "
                  f"{prof['kernels']} kernels {prof['kernel_us'] / 1e3:.3f} ms GPU (graph {gprof['kernels']} / {gprof['kernel_us'] / 1e3:.3f} ms), "
                  f"{gr['telemetry']['sm_mhz_median']:.0f} MHz {gr['telemetry']['power_w_median']:.0f} W")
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
    W.save("token_" + name, res)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "qwen0.5b")

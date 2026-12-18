"""m_l6.py: lesson 6's own measurement on the bench (GPU 0): one training step of the 0.5B guest, timed with the course
world's harness (../../../src/world/bench.py: warm-up, 5 repeats, SM clock and power over each timed window).

  P=~/kb_data/hardware/venv/bin/python
  sh ../../../src/world/gpu.sh pm-l6 $P m_l6.py          # about 4 minutes
Writes ../runs/l6_train.json (this page's src/runs/, not the world's runs/).

The step: Qwen2.5-0.5B-Instruct (the course's guest model) with fp32 weights (the master copy), forward and backward under
bf16 autocast (matmuls in bf16 on the tensor cores), next-token cross-entropy on random tokens, then fused AdamW: the usual
mixed-precision recipe (LLM training lesson 3). Shapes: 4 sequences of 1,024 tokens and 1 sequence of 4,096 tokens (the same
4,096 tokens a step, more attention in the second), plus the first shape under torch.compile.
FLOPs: PyTorch's own counter (torch.utils.flop_counter.FlopCounterMode) over one forward and backward, after the timing,
split by operator (matmuls against attention). It counts attention's full score square, not the causal half.
Each repeat lasts about 4 s, so the clock and power are sustained values (world README, the measurement protocol).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../src/world"))
import torch  # noqa: E402

import bench as W  # noqa: E402
import token_lib as T  # noqa: E402

W.RUNS = os.path.join(HERE, "../runs")


def make_step(model, opt, ids):
    def step():
        with torch.autocast("cuda", dtype=torch.bfloat16):
            out = model(input_ids=ids, labels=ids, use_cache=False)
        out.loss.backward()
        opt.step()
        opt.zero_grad(set_to_none=True)
    return step


def count(model, ids):
    from torch.utils.flop_counter import FlopCounterMode
    fc = FlopCounterMode(display=False)
    with fc:
        with torch.autocast("cuda", dtype=torch.bfloat16):
            out = model(input_ids=ids, labels=ids, use_cache=False)
        out.loss.backward()
    model.zero_grad(set_to_none=True)
    g = fc.get_flop_counts().get("Global", {})
    by = {str(k).split(".")[-1] if not isinstance(k, str) else k: int(v) for k, v in g.items()}
    by = {}
    for k, v in g.items():
        name = getattr(k, "__name__", str(k))
        by[name] = by.get(name, 0) + int(v)
    return int(fc.get_total_flops()), by


def main():
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready()
    W.log(msg)
    if not ok:
        sys.exit("GPU busy: " + msg)
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained(T.snapshot("qwen0.5b"), dtype=torch.float32).to(dev)
    model.train()
    d = T.describe(model)
    W.log("params", d["params"], "attn", model.config._attn_implementation)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-6, fused=True)
    g = torch.Generator(device=dev).manual_seed(0)
    rows = []
    shapes = [(4, 1024, False), (1, 4096, False), (4, 1024, True)]
    with W.Telemetry() as tel:
        W.spin_up()
        for b, s, comp in shapes:
            ids = torch.randint(0, 150000, (b, s), device=dev, generator=g)
            m = torch.compile(model) if comp else model
            step = make_step(m, opt, ids)
            try:
                if comp:
                    W.log("compiling ...")
                    for _ in range(3):
                        step()
                    W.sync()
                r = W.measure(step, telemetry=tel, target_s=4.0, warm=3, batch=b, seq=s, compiled=comp,
                              tokens=b * s)
            except torch.OutOfMemoryError as e:
                W.log("OOM", b, s, comp, str(e)[:200])
                torch.cuda.empty_cache()
                continue
            r["peak_mem_bytes"] = torch.cuda.max_memory_allocated()
            torch.cuda.reset_peak_memory_stats()
            sec = r["s_per_call"]["median"]
            r["tokens_per_s"] = b * s / sec
            t = r["telemetry"]
            W.log(f"b{b} s{s} compiled={comp}: {sec*1e3:.1f} ms/step, {b*s/sec:,.0f} tokens/s, "
                  f"{t['sm_mhz_median']} MHz, {t['power_w_median']} W ({t.get('power_source')}), spread {r['s_per_call']['spread']:.3f}")
            rows.append(r)
        # FLOP counts after all timing (a counting pass slows nothing that follows, but keep it last anyway)
        for r in rows:
            if r["compiled"]:
                continue
            ids = torch.randint(0, 150000, (r["batch"], r["seq"]), device=dev, generator=g)
            tot, by = count(model, ids)
            r["flops_counted"] = tot
            r["flops_by_op"] = by
            r["tflops_counted"] = tot / r["s_per_call"]["median"] / 1e12
            W.log(f"b{r['batch']} s{r['seq']}: counted {tot/1e12:.3f} TFLOP per step ({tot/r['tokens']/1e9:.3f} GFLOP/token), "
                  f"{r['tflops_counted']:.1f} TFLOP/s; by op {by}")
        for r in rows:
            if r["compiled"]:
                base = [x for x in rows if not x["compiled"] and x["batch"] == r["batch"] and x["seq"] == r["seq"]]
                if base:
                    r["flops_counted"] = base[0]["flops_counted"]
                    r["tflops_counted"] = r["flops_counted"] / r["s_per_call"]["median"] / 1e12
    W.save("l6_train", {"what": "one training step of Qwen2.5-0.5B-Instruct: fp32 weights, bf16 autocast, cross-entropy, "
                                 "fused AdamW; FLOPs from torch.utils.flop_counter (full attention square)",
                        "model": d, "rows": rows})


def kcat(name):
    n = name.lower()
    if "adam" in n:
        return "optimizer"
    return T.classify(name)


def profile():
    """Second process: one eager 4 x 1,024 training step under the PyTorch profiler (after warm-up), GPU kernel time summed
    by category, and the step's wall time in the same process for comparison. Writes ../runs/l6_profile.json."""
    W.require_lock()
    dev = W.setup_torch()
    ok, msg = W.gpu_ready()
    W.log(msg)
    if not ok:
        sys.exit("GPU busy: " + msg)
    from transformers import AutoModelForCausalLM
    from torch.profiler import profile as prof_, ProfilerActivity
    model = AutoModelForCausalLM.from_pretrained(T.snapshot("qwen0.5b"), dtype=torch.float32).to(dev)
    model.train()
    opt = torch.optim.AdamW(model.parameters(), lr=1e-6, fused=True)
    g = torch.Generator(device=dev).manual_seed(0)
    ids = torch.randint(0, 150000, (4, 1024), device=dev, generator=g)
    step = make_step(model, opt, ids)
    with W.Telemetry() as tel:
        W.spin_up()
        r = W.measure(step, telemetry=tel, target_s=4.0, warm=3, batch=4, seq=1024, compiled=False, tokens=4096)
        W.log("timed first:", r["s_per_call"]["median"] * 1e3, "ms", r["telemetry"]["sm_mhz_median"], "MHz")
        n = 5
        with prof_(activities=[ProfilerActivity.CUDA]) as pr:
            for _ in range(n):
                step()
            W.sync()
    ev = [e for e in pr.events() if e.device_type.name == "CUDA"]
    cats, counts, mm = {}, {}, []
    for e in ev:
        c = kcat(e.name)
        cats[c] = cats.get(c, 0.0) + e.device_time_total / n
        counts[c] = counts.get(c, 0) + 1
    tot = sum(cats.values())
    top = {}
    for e in ev:
        if kcat(e.name) == "matmul":
            k = e.name[:80]
            top[k] = top.get(k, 0.0) + e.device_time_total / n
    out = {"step_timed": r, "profiled_steps": n,
           "kernel_us_per_step_by_category": {k: round(v, 1) for k, v in cats.items()},
           "kernels_per_step_by_category": {k: v // n for k, v in counts.items()},
           "kernel_us_per_step_total": round(tot, 1),
           "matmul_kernels_top": sorted(([k, round(v, 1)] for k, v in top.items()), key=lambda x: -x[1])[:12]}
    W.log(out["kernel_us_per_step_by_category"], out["kernels_per_step_by_category"], tot)
    W.save("l6_profile", out)


if __name__ == "__main__":
    profile() if sys.argv[1:] == ["profile"] else main()

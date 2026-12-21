"""q8_prof.py: lesson 8's kernel times. For each stored format, one vLLM server (CUDA graphs on, as served) with the
torch profiler; one user sends one request (512 random prompt tokens, 64 answer tokens) while the profiler runs; the
trace's GPU kernels are summed by kind over the decode steps (the prefill's kernels are dropped by time: every kernel
before the first decode step's attention, see split below). The question: how long does each format's weight
multiply take per decode step, and how close does its kernel come to the card's measured bandwidth?

Configurations (the same flags as q8_runs.py): bf16, fp8 (--quantization fp8_per_tensor), awq (Qwen's AWQ file, vLLM's
own kernel choice), awq_triton (the same file, --linear-backend triton). FlashAttention 2 everywhere.
Traces go to ~/kb_data/inference/l8/prof_<config>/ (large); runs/q8_prof.json keeps the sums.
Run under the bench lock: sh ../../src/world/gpu.sh inf-l8 <venv python> code/q8_prof.py [configs...]
"""
import glob, gzip, json, os, sys, time, urllib.request
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
sys.path.insert(0, os.path.abspath(os.path.join(SRC, "..", "..", "src", "world")))
import serve_lib as S
S.RUNS = os.path.join(SRC, "runs")
BIG = os.path.join(S.DATA, "l8")

CONFIGS = {
    "bf16": (S.MODEL_7B, []),
    "fp8": (S.MODEL_7B, ["--quantization", "fp8_per_tensor"]),
    "awq": (S.MODEL_AWQ, []),
    "awq_triton": (S.MODEL_AWQ, ["--linear-backend", "triton"]),
}
OUT_TOKENS = 64
# the 7B's four multiplied matrices per layer (rows K x columns N) and the bytes each weight takes in each format
MATS = [("qkv_proj", 3584, 4608), ("o_proj", 3584, 3584), ("gate_up_proj", 3584, 37888), ("down_proj", 18944, 3584)]
BYTES_PER_WEIGHT = {"bf16": 2.0, "fp8": 1.0, "awq": 0.5 + 2.5 / 128, "awq_triton": 0.5 + 2.5 / 128}


def kind(name):
    n = name.lower()
    # torch.compile's fused kernels (triton_poi_/triton_red_/triton_per_...) are named after every op they hold, including
    # the matmul they feed ("..._cutlass_scaled_mm_...", "..._marlin_gemm_..."); they never do the matmul, so sort them by
    # their own work first
    if n.startswith(("triton_poi_", "triton_red_", "triton_per_")):
        if "amax" in n or "reciprocal" in n and "clamp" in n:
            return "activation quantize (fp8), fused with the norm or SiLU"
        if "rms_norm" in n:
            return "norms"
        if "silu" in n:
            return "activation (SiLU)"
        return "other"
    if "flash" in n or "fmha" in n or "attn" in n and "fwd" in n:
        return "attention"
    if "marlin" in n:
        return "weights: Marlin int4 matmul"
    if "w4a16" in n or "_triton_w4" in n:
        return "weights: Triton int4 matmul"
    if "cutlass" in n and ("fp8" in n or "e4m3" in n or "scaled" in n or "3x" in n) or "sm120_xmma" in n:
        return "weights: CUTLASS fp8 matmul"
    if "quant" in n and "fp8" in n or "per_token_quant" in n or "scaled_fp8" in n or "dynamic" in n and "quant" in n:
        return "activation quantize (fp8)"
    if "gemm" in n or "gemv" in n or "nvjet" in n or "cublas" in n or "s16816" in n or "splitk" in n.replace("_", ""):
        return "weights: bf16 or fp16 matmul (cuBLAS)"
    if "rms" in n or "norm" in n:
        return "norms"
    if "rotary" in n or "rope" in n:
        return "rotary"
    if "silu" in n or "act_and_mul" in n:
        return "activation (SiLU)"
    if "reshape_and_cache" in n or "cache" in n:
        return "write KV cache"
    if "sampl" in n or "argmax" in n or "topk" in n or "softmax" in n or "log_softmax" in n:
        return "sampling and log-probabilities"
    return "other"


def post(srv, path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{srv.port}{path}", data=json.dumps(body or {}).encode(),
                                 headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=600).read()


def run(cfg):
    model, args = CONFIGS[cfg]
    pdir = os.path.join(BIG, f"prof_{cfg}")
    os.makedirs(pdir, exist_ok=True)
    for f in glob.glob(os.path.join(pdir, "*")):
        os.remove(f)
    pc = json.dumps({"profiler": "torch", "torch_profiler_dir": pdir, "torch_profiler_with_stack": False})
    srv = S.Server("vllm", model, tag=f"l8_prof_{cfg}", args=["--gpu-memory-utilization", "0.9", "--profiler-config", pc] + args,
                   attention="FLASH_ATTN", max_wait=300)
    srv.__enter__()
    try:
        S.warmup(srv)
        req = S.random_requests(1, 512, OUT_TOKENS, seed=S.seed_for("l8", "prof", cfg, 0, 0))
        post(srv, "/start_profile")
        r = S.run_load(srv, req, 1, label=f"{cfg} prof")
        post(srv, "/stop_profile")
        time.sleep(5)
    finally:
        srv.__exit__()
    json.dump({"tpot_ms": r["summary"]["tpot_ms"]["median"]}, open(os.path.join(pdir, "tpot.json"), "w"))
    return analyze(cfg)


def analyze(cfg):
    """sum one configuration's kept trace (no GPU): python3 code/q8_prof.py --analyze [configs]"""
    model, args = CONFIGS[cfg]
    pdir = os.path.join(BIG, f"prof_{cfg}")
    r = {"summary": {"tpot_ms": {"median": json.load(open(os.path.join(pdir, "tpot.json")))["tpot_ms"]}}}
    files = sorted(glob.glob(os.path.join(pdir, "**", "*.json*"), recursive=True), key=os.path.getsize)
    tr = files[-1]
    op = gzip.open if tr.endswith(".gz") else open
    ev = json.load(op(tr, "rt"))
    ev = ev["traceEvents"] if isinstance(ev, dict) else ev
    ks = sorted([e for e in ev if e.get("ph") == "X" and e.get("cat") == "kernel"], key=lambda e: e["ts"])
    # steps: a kernel that runs exactly once per step (count = the request's steps, 1 prefill + 63 decode, give or take
    # the warm-up's tail) marks the boundaries; each interval between two of its runs holds one step's kernels. The first
    # two intervals (the prefill) and the last are dropped.
    cnt = defaultdict(int)
    for e in ks:
        cnt[e["name"]] += 1
    cands = [n for n, c in cnt.items() if OUT_TOKENS - 2 <= c <= OUT_TOKENS + 2]
    marker = min(cands, key=lambda n: next(e["ts"] for e in ks if e["name"] == n))
    ts = [e["ts"] for e in ks if e["name"] == marker]
    att = [e for e in ks if kind(e["name"]) == "attention"]
    steps = [[e for e in ks if a <= e["ts"] < b] for a, b in zip(ts, ts[1:])]
    dec = steps[2:-1]
    sums = defaultdict(float)
    names = defaultdict(float)
    nkind = {}
    for st in dec:
        for e in st:
            sums[kind(e["name"])] += e["dur"] / 1000
            names[e["name"][:120]] += e["dur"] / 1000
            nkind[e["name"][:120]] = kind(e["name"])
    n = len(dec)
    # per matrix: in each decode step the layer weights' kernels run in the order qkv, o, gate_up, down, 28 times
    # (bf16 adds the output layer as a 113th cuBLAS call, dropped here); kept only when a step has exactly 112 or 113
    per_mat = {}
    wk = [[e for e in st if kind(e["name"]).startswith("weights:")] for st in dec]
    if wk and all(len(x) in (112, 113) for x in wk):
        for j, (nm, K, N) in enumerate(MATS):
            t = sorted(sum(x[i]["dur"] for i in range(j, 112, 4)) / 28 / 1000 for x in wk)[len(wk) // 2]
            gb = K * N * BYTES_PER_WEIGHT[cfg] / 1e9
            per_mat[nm] = {"K": K, "N": N, "ms_median_step": t, "gb": gb, "gb_s": gb / t * 1000}
    per = {k: v / n for k, v in sums.items()}
    span = [(st[-1]["ts"] + st[-1]["dur"] - st[0]["ts"]) / 1000 for st in dec]
    out = {"config": cfg, "model": model, "args": args, "attention": "FLASH_ATTN",
           "kernels_total": len(ks), "attention_kernels": len(att), "marker_kernel": marker[:80], "marker_count": len(ts), "decode_steps_used": n,
           "per_step_ms": dict(sorted(per.items(), key=lambda x: -x[1])),
           "busy_ms_per_step": sum(per.values()), "per_matrix": per_mat,
           "weight_kernels_per_step": sorted(len(x) for x in wk)[len(wk) // 2] if wk else 0,
           "span_ms_per_step_median": sorted(span)[len(span) // 2],
           "top_kernels_ms_per_step": {k: v / n for k, v in sorted(names.items(), key=lambda x: -x[1])[:15]},
           "top_kernels_kind": {k: nkind[k] for k, v in sorted(names.items(), key=lambda x: -x[1])[:15]},
           "tpot_ms": r["summary"]["tpot_ms"]["median"]}
    print(json.dumps(out, indent=1)[:3000], flush=True)
    return out


if __name__ == "__main__":
    only = "--analyze" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--analyze"]
    if not only:
        S.require_lock()
    res = {}
    for c in (args or list(CONFIGS)):
        try:
            res[c] = analyze(c) if only else run(c)
        except Exception as e:
            res[c] = {"error": repr(e)[-800:]}
            print(c, "FAILED", e, flush=True)
    S.save("q8_prof", {"doc": __doc__, "runs": res})

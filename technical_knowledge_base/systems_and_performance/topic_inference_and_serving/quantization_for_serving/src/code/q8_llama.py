"""q8_llama.py: the same 7B in llama.cpp, a second engine with its own 4-bit kernels (Reading sections 3 and 6).

  cd src; KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l8 ~/kb_data/inference/venv/bin/python code/q8_llama.py

llama.cpp b13525 built here with CUDA (the world's build), GPU 0, every layer on the GPU, flash attention on.
GGUF files made by the world from the same Qwen2.5-7B-Instruct checkpoint (bf16; Q8_0; Q4_K_M with no importance matrix).
  bench   llama-bench: a 512-token prompt (pp512) and 128 generated tokens (tg128) at batch 1, 5 repetitions each.
  ppl     llama-perplexity on the same text as q8_runs.py's ppl step (the world's 8 long documents, joined), context
          1,024, 24 chunks (llama-perplexity scores the second half of each chunk: 12,288 tokens); the bf16 file's
          logits are saved (in ~/kb_data/inference/l8/, about 3.7 GB) and Q8_0 and Q4_K_M are compared with them:
          perplexity, KL divergence and how often the most likely token is the same.
Writes runs/q8_llama.json.
"""
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

BIG = os.path.join(S.DATA, "l8")
G = os.path.join(S.DATA, "gguf")
FILES = ["qwen2.5-7B-instruct-bf16.gguf", "qwen2.5-7B-instruct-Q8_0.gguf", "qwen2.5-7B-instruct-Q4_K_M.gguf"]
ENV = dict(os.environ, LD_LIBRARY_PATH=os.path.join(S.VENV, "lib/python3.12/site-packages/nvidia/cu13/lib"),
           CUDA_VISIBLE_DEVICES="0", CUDA_DEVICE_ORDER="PCI_BUS_ID")


def run(cmd, timeout=1800):
    S.touch_lock()
    p = subprocess.run(["nice", "-n", "15"] + cmd, capture_output=True, text=True, env=ENV, timeout=timeout)
    S.touch_lock()
    return p


def main():
    out = {"doc": __doc__}
    out["bench"] = {}
    for g in FILES:
        p = run([os.path.join(S.LLAMA_BIN, "llama-bench"), "-m", os.path.join(G, g), "-ngl", "99", "-fa", "1",
                 "-p", "512", "-n", "128", "-r", "5", "-t", "8", "-o", "json"])
        try:
            out["bench"][g] = [{k: x.get(k) for k in ("build_commit", "n_prompt", "n_gen", "avg_ts", "stddev_ts", "model_size",
                                                      "model_type", "gpu_info", "flash_attn", "samples_ts")} for x in json.loads(p.stdout)]
        except Exception:
            out["bench"][g] = {"error": p.stderr[-1500:]}
        print(g, json.dumps(out["bench"][g])[:600], flush=True)
    txt = os.path.join(BIG, "ppl_text.txt")
    docs = [json.loads(l)["prompt"] for l in open(os.path.join(WORLD, "workloads", "long_document.jsonl"))]
    open(txt, "w").write("\n\n".join(docs))
    base = os.path.join(BIG, "bf16_logits.kld")
    pp = os.path.join(S.LLAMA_BIN, "llama-perplexity")
    common = ["-f", txt, "-c", "1024", "--chunks", "24", "-ngl", "99", "-fa", "on", "-t", "8"]
    out["ppl"] = {}
    for g in FILES:
        if "bf16" in g:
            cmd = [pp, "-m", os.path.join(G, g), "--kl-divergence-base", base] + common
        else:
            cmd = [pp, "-m", os.path.join(G, g), "--kl-divergence-base", base, "--kl-divergence"] + common
        p = run(cmd)
        log = p.stdout + p.stderr
        open(os.path.join(BIG, f"ppl_{g}.log"), "w").write(log)
        d = {"rc": p.returncode}
        m = re.findall(r"Final estimate: PPL = ([\d.]+) \+/- ([\d.]+)", log)
        if m:
            d["ppl"], d["ppl_err"] = float(m[-1][0]), float(m[-1][1])
        for key, pat in (("mean_ppl_q", r"Mean PPL\(Q\)\s*:\s*([\d.]+)"), ("mean_ppl_base", r"Mean PPL\(base\)\s*:\s*([\d.]+)"),
                         ("mean_kld", r"Mean\s+KLD:\s*([\d.]+)\s*±\s*([\d.]+)"), ("kld_99", r"99\.0%\s+KLD:\s*([\d.]+)"),
                         ("same_top_p", r"Same top p:\s*([\d.]+)\s*±\s*([\d.]+)"), ("mean_ln_ratio", r"Mean\s+ln\(PPL\(Q\)/PPL\(base\)\)\s*:\s*([-\d.]+)"),
                         ("tokens", r"tokenizing the input \.\.\.\s*\n.*?(\d+) tokens"), ("n_chunk", r"calculating perplexity over (\d+) chunks")):
            mm = re.search(pat, log, re.S)
            if mm:
                d[key] = float(mm.group(1)) if len(mm.groups()) == 1 else [float(x) for x in mm.groups()]
        out["ppl"][g] = d
        print(g, d, flush=True)
    S.RUNS = os.path.join(SRC, "runs")
    S.save("q8_llama", out)


if __name__ == "__main__":
    S.require_lock()
    main()

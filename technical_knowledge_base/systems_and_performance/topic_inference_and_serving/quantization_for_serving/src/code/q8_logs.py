"""q8_logs.py: the start-up facts of every lesson 8 server, read from its vLLM log (kept outside the repo in the world's
logs folder, srv_l8_<config>.log): the table "Backends selected" (which kernel multiplies which layers), the cache room
("GPU KV cache size"), the memory the weights took, the attention backend and cache dtype from the engine config, and
the online quantization line. Only these facts are kept (no paths). Writes runs/q8_logs.json.
"""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
LOGS = os.path.expanduser("~/kb_data/inference/world/logs")
out = {"doc": __doc__, "configs": {}}
for p in sorted(glob.glob(os.path.join(LOGS, "srv_l8_*.log"))):
    cfg = os.path.basename(p)[7:-4]
    t = open(p, errors="replace").read()
    d = {}
    d["kernels"] = [{"layer": m.group(1), "count": int(m.group(2)), "backend": m.group(3).strip(), "modules": m.group(4).strip()}
                    for m in re.finditer(r"\]\s+(linear|attention|moe\w*)\s+\|\s+(\d+)\s+\|\s+([^|]+?)\s+\|\s+(.+)", t)]
    m = re.findall(r"GPU KV cache size: ([\d,]+) tokens", t)
    if m:
        d["kv_tokens"] = int(m[-1].replace(",", ""))
    m = re.search(r"Model loading took ([\d.]+) GiB memory", t)
    if m:
        d["weights_gib"] = float(m.group(1))
    m = re.findall(r"Memory after warmup: ([\d.]+) GiB free", t)
    if m:
        d["free_after_warmup_gib"] = float(m[-1])
    m = re.findall(r"([\d.]+) GiB for peak activation", t)
    if m:
        d["peak_activation_gib"] = float(m[-1])
    m = re.search(r"kv_cache_dtype=(\w+)", t)
    if m:
        d["kv_cache_dtype"] = m.group(1)
    m = re.search(r"quantization=(\w+)", t)
    if m:
        d["quantization"] = m.group(1)
    m = re.search(r"Using (\w+) attention backend|attention backend[^\n]*?(FLASH_ATTN|FLASHINFER|TRITON_ATTN)", t)
    if m:
        d["attention"] = m.group(1) or m.group(2)
    m = re.search(r"Quantizing (\d+) layers of types: ([^\n]+)", t)
    if m:
        d["online_quantization"] = f"{m.group(1)} layers: " + re.sub(r"\s+", " ", m.group(2))[:300]
    d["warnings"] = sorted({re.sub(r"^.*?WARNING \S+ \S+ \[[^\]]+\] ", "", l)[:220] for l in t.splitlines()
                            if "WARNING" in l and "FlashInfer's precompiled" not in l})[:8]
    m = re.findall(r"(ValueError: [^\n]{0,400})", t)
    if m:
        d["error"] = m[-1]
    out["configs"][cfg] = d
s = json.dumps(out, indent=1)
assert os.path.expanduser("~") not in s, "a path leaked"
open(os.path.join(SRC, "runs", "q8_logs.json"), "w").write(s)
for k, v in out["configs"].items():
    print(k, v.get("kv_tokens"), v.get("weights_gib"), v.get("kv_cache_dtype"), v.get("attention"),
          [(x["count"], x["backend"]) for x in v["kernels"]], v.get("error", "")[:120])

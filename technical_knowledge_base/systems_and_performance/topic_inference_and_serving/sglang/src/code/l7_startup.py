"""l7_startup.py: the lines SGLang 1.0.1 and vLLM 0.35.0 printed at start on the desk (lesson 7, section 1), from the server
logs of l7_trade.py's runs (the world's log folder), kept small in runs/l7_startup.json.
usage: python3 src/code/l7_startup.py   (after l7_trade.py)
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(os.path.expanduser("~"), "kb_data", "inference", "world", "logs")
out = {}
t = open(os.path.join(LOGS, "srv_l7_sgl.log"), errors="replace").read()
g = lambda pat, s=t: re.search(pat, s).group(1)
out["sgl"] = {"mem_fraction_static": float(g(r"'mem_fraction_static': ([\d.]+)")),
              "attention_backend": g(r"'attention_backend': '(\w+)'"),
              "page_size": int(g(r"'page_size': (\d+)")),
              "schedule_policy": g(r"'schedule_policy': '([\w-]+)'"),
              "chunked_prefill_size": int(g(r"'chunked_prefill_size': (\d+)")),
              "max_prefill_tokens": int(g(r"'max_prefill_tokens': (\d+)")),
              "enable_mixed_chunk": g(r"'enable_mixed_chunk': (\w+)"),
              "disable_overlap_schedule": g(r"'disable_overlap_schedule': (\w+)"),
              "gpu_mem_gib_at_start": float(g(r"Load weight begin\. avail mem=([\d.]+) GB")),
              "weights_gib": float(g(r"Load weight end\..*?mem usage=([\d.]+) GB")),
              "kv_tokens": int(g(r"KV Cache is allocated\. .*?#tokens: (\d+)")),
              "kv_k_gib": float(g(r"K size: ([\d.]+) GB")), "kv_v_gib": float(g(r"V size: ([\d.]+) GB")),
              "max_running_requests": int(g(r"max_running_requests=(\d+)")),
              "tree": g(r"(Tree Core: \w+)") if re.search(r"Tree Core: \w+", t) else None,
              "line_kv": g(r"(KV Cache is allocated\.[^\n]*)").split("] ")[-1],
              "line_max": g(r"(max_total_num_tokens=[^\n]*)")}
# the card's memory as the driver reports it (MiB): nvidia-smi --query-gpu=memory.total on the desk's GPU 0
out["sgl"]["gpu_mem_gib"] = 32607 / 1024
for k in ("sgl_mix", "sgl_mix2048"):
    m = open(os.path.join(LOGS, f"srv_l7_{k}.log"), errors="replace").read()
    out[k] = {"mem_fraction_static": float(re.search(r"'mem_fraction_static': ([\d.]+)", m).group(1)),
              "kv_tokens": int(re.search(r"KV Cache is allocated\. .*?#tokens: (\d+)", m).group(1))}
for k in ("vllm_fa2", "vllm_fi"):
    v = open(os.path.join(LOGS, f"srv_l7_{k}.log"), errors="replace").read()
    out[k] = {"kv_tokens": int(re.findall(r"GPU KV cache size: ([\d,]+) tokens", v)[-1].replace(",", "")),
              "weights_gib": float(re.search(r"Model loading took ([\d.]+) GiB", v).group(1))}
json.dump(out, open(os.path.join(os.path.dirname(HERE), "runs", "l7_startup.json"), "w"), indent=1)
print(json.dumps(out, indent=1))

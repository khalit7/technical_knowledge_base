"""q8_bytes.py: the bytes one decode step reads, for each way of storing the 7B (Reading sections 1 to 3). CPU only.

  ~/kb_data/inference/venv/bin/python code/q8_bytes.py

Counted from the files themselves (tensor shapes and types in their headers), with the course's counting rule: only
multiplied weights count, so the input table (one row looked up per token) is left out; the output layer is counted.
  bf16   Qwen2.5-7B-Instruct's safetensors (bf16): every tensor but model.embed_tokens.
  fp8    the same tensors, with the 112 linear weights at 1 byte each plus one fp32 scale per matrix (what vLLM's
         fp8_per_tensor does at load); biases, norms and the output layer stay bf16 (its start-up log).
  awq    Qwen2.5-7B-Instruct-AWQ's safetensors: qweight (int32, 8 codes each), qzeros (int32, 8 per word), scales (fp16),
         biases, norms and the output layer (fp16); every tensor but the input table.
  gguf   llama.cpp's GGUF files (bf16, Q8_0, Q4_K_M), every tensor but token_embd.weight, with each tensor's type.
Writes runs/q8_bytes.json.
"""
import glob, json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
HUB = os.path.expanduser("~/.cache/huggingface/hub")
GGUF = os.path.expanduser("~/kb_data/inference/gguf")
sys.path.insert(0, os.path.expanduser("~/kb_data/inference/llama.cpp/src/gguf-py"))
SIZE = {"BF16": 2, "F16": 2, "F32": 4, "I32": 4, "U8": 1, "I8": 1, "F8_E4M3": 1}
BW = 1684e9          # the bench's measured DRAM read, bytes/s (hardware course world)


def st_tensors(repo, rev):
    out = {}
    for p in sorted(glob.glob(os.path.join(HUB, f"models--{repo.replace('/', '--')}", "snapshots", rev, "*.safetensors"))):
        with open(p, "rb") as f:
            n = struct.unpack("<Q", f.read(8))[0]
            h = json.loads(f.read(n))
        for k, v in h.items():
            if k == "__metadata__":
                continue
            numel = 1
            for d in v["shape"]:
                numel *= d
            out[k] = {"dtype": v["dtype"], "shape": v["shape"], "numel": numel, "bytes": numel * SIZE[v["dtype"]]}
    return out


def linear_names(t):
    return [k for k in t if k.endswith(".weight") and ("_proj" in k) and "layers." in k]


def main():
    res = {}
    bf = st_tensors("Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28")
    emb = bf["model.embed_tokens.weight"]["bytes"]
    total = sum(v["bytes"] for v in bf.values())
    lin = linear_names(bf)
    lin_numel = sum(bf[k]["numel"] for k in lin)
    rest = total - emb - sum(bf[k]["bytes"] for k in lin)          # output layer, biases, norms (bf16)
    head = bf["lm_head.weight"]["bytes"]
    res["bf16"] = {"stored_bytes": total, "input_table_bytes": emb, "read_bytes": total - emb,
                   "linear_matrices": len(lin), "linear_weights": lin_numel, "output_layer_bytes": head,
                   "other_bytes": rest - head}
    # vLLM's online fp8: q_proj, k_proj, v_proj are fused into one qkv_proj (and gate, up into gate_up_proj) before
    # quantizing, so there is one scale per fused matrix: 4 per layer, 112 in all (its log: "Quantizing 112 layers").
    fp8_read = lin_numel * 1 + 112 * 4 + rest
    res["fp8"] = {"read_bytes": fp8_read, "linear_bytes": lin_numel, "scales_bytes": 112 * 4, "output_layer_bytes": head,
                  "other_bytes": rest - head}
    aw = st_tensors("Qwen/Qwen2.5-7B-Instruct-AWQ", "b25037543e9394b818fdfca67ab2a00ecc7dd641")
    a_emb = aw["model.embed_tokens.weight"]["bytes"]
    a_total = sum(v["bytes"] for v in aw.values())
    q = sum(v["bytes"] for k, v in aw.items() if k.endswith(".qweight"))
    z = sum(v["bytes"] for k, v in aw.items() if k.endswith(".qzeros"))
    s = sum(v["bytes"] for k, v in aw.items() if k.endswith(".scales"))
    a_head = aw["lm_head.weight"]["bytes"]
    res["awq"] = {"stored_bytes": a_total, "input_table_bytes": a_emb, "read_bytes": a_total - a_emb, "codes_bytes": q,
                  "zeros_bytes": z, "scales_bytes": s, "output_layer_bytes": a_head,
                  "other_bytes": a_total - a_emb - q - z - s - a_head,
                  "bits_per_linear_weight": 8 * (q + z + s) / lin_numel}
    try:
        import gguf
        for name in ("bf16", "Q8_0", "Q4_K_M"):
            p = os.path.join(GGUF, f"qwen2.5-7B-instruct-{name}.gguf")
            r = gguf.GGUFReader(p)
            per = {}
            emb_b = 0
            types = {}
            for t in r.tensors:
                b = int(t.n_bytes)
                if t.name == "token_embd.weight":
                    emb_b = b
                    types["token_embd"] = t.tensor_type.name
                    continue
                per[t.name] = b
                if t.name == "output.weight":
                    types["output"] = t.tensor_type.name
                elif t.name.endswith("ffn_down.weight") or t.name.endswith("attn_v.weight") or t.name.endswith("attn_q.weight"):
                    types.setdefault(t.name.split(".")[-2], {}).setdefault(t.tensor_type.name, 0)
                    types[t.name.split(".")[-2]][t.tensor_type.name] += 1
            res["gguf_" + name] = {"file_bytes": os.path.getsize(p), "input_table_bytes": emb_b,
                                   "read_bytes": sum(per.values()), "output_layer_bytes": per.get("output.weight"),
                                   "types": types}
    except Exception as e:
        res["gguf_error"] = repr(e)
    for k, v in res.items():
        if isinstance(v, dict) and "read_bytes" in v:
            v["read_gb"] = v["read_bytes"] / 1e9
            v["floor_ms"] = v["read_bytes"] / BW * 1e3
    res["bandwidth_bytes_s"] = BW
    json.dump(res, open(os.path.join(SRC, "runs", "q8_bytes.json"), "w"), indent=1)
    for k, v in res.items():
        if isinstance(v, dict) and "read_gb" in v:
            print(f"{k:12s} read {v['read_gb']:.3f} GB  floor {v['floor_ms']:.2f} ms", {kk: vv for kk, vv in v.items() if kk in ('types',)})


if __name__ == "__main__":
    main()

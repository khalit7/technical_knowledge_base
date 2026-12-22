"""l9_bytes.py: the 7B's files byte by byte (lesson 9, sections 1 and 2). CPU only, reads headers and a few blocks; seconds.

  cd src; ~/kb_data/inference/venv/bin/python code/l9_bytes.py

Reads (never writes) the 7B's safetensors shards (Hugging Face cache, revision a09a3545) and the world's three GGUF files
(bf16, Q8_0, Q4_K_M, made with llama.cpp b13525's convert_hf_to_gguf.py and llama-quantize, no importance matrix).
  safetensors  the first bytes of shard 1 (8-byte header length, then JSON), the header's entry for one matrix, totals.
  gguf         the first bytes of each file (magic, version, tensor count, metadata count), the metadata (which keys take
               the most bytes: the tokenizer), the tensor table (name, type, shape as stored), the type mix by bytes,
               and the bytes one decode step reads (every multiplied matrix: all tensors but the input table token_embd),
               and the bytes of each layer (for section 5's split).
  blocks       one Q8_0 block (32 weights) and one Q4_K super-block (256 weights) of the same real row,
               blk.14.attn_q.weight row 0 (= model.layers.14.self_attn.q_proj.weight row 0), decoded by hand from
               their raw bytes, checked against gguf-py's own dequantizer, and compared with the bf16 originals.
Writes runs/l9_bytes.json.
"""
import json, os, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
DATA = os.path.expanduser("~/kb_data/inference")
sys.path.insert(0, os.path.join(DATA, "llama.cpp", "src", "gguf-py"))
import gguf
from gguf import GGUFReader, GGMLQuantizationType as QT

SNAP = os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28")
G = os.path.join(DATA, "gguf")
FILES = {"bf16": "qwen2.5-7B-instruct-bf16.gguf", "Q8_0": "qwen2.5-7B-instruct-Q8_0.gguf", "Q4_K_M": "qwen2.5-7B-instruct-Q4_K_M.gguf"}
ROW_ST, ROW_GG = "model.layers.14.self_attn.q_proj.weight", "blk.14.attn_q.weight"


def hexrows(b, n=4):
    return [" ".join(f"{x:02x}" for x in b[i:i + 16]) for i in range(0, 16 * n, 16)]


def bf16_to_f32(u16):
    return (u16.astype(np.uint32) << 16).view(np.float32)


def safetensors_part():
    shards = sorted(f for f in os.listdir(SNAP) if f.endswith(".safetensors"))
    out = {"shards": shards, "tensors": 0, "bytes_total": 0, "dtypes": {}}
    first = None
    for sh in shards:
        p = os.path.join(SNAP, sh)
        with open(p, "rb") as f:
            raw8 = f.read(8)
            n = struct.unpack("<Q", raw8)[0]
            hdr = f.read(n)
        meta = json.loads(hdr)
        if first is None:
            first = {"file": sh, "first_bytes_hex": hexrows(raw8 + hdr[:56]), "header_len": n,
                     "header_start": hdr[:160].decode(errors="replace"), "file_bytes": os.path.getsize(p)}
        for k, v in meta.items():
            if k == "__metadata__":
                out["metadata"] = v
                continue
            out["tensors"] += 1
            out["dtypes"][v["dtype"]] = out["dtypes"].get(v["dtype"], 0) + 1
            out["bytes_total"] += v["data_offsets"][1] - v["data_offsets"][0]
            if k in (ROW_ST, "model.layers.14.mlp.down_proj.weight", "model.embed_tokens.weight", "lm_head.weight"):
                out.setdefault("entries", {})[k] = dict(v, shard=sh, header_len=n)
    out["first"] = first
    return out


def field_value(fl):
    try:
        if fl.types and fl.types[0] == gguf.GGUFValueType.ARRAY:
            return f"array of {len(fl.data)}"
        v = fl.parts[fl.data[0]]
        if fl.types[0] == gguf.GGUFValueType.STRING:
            s = bytes(v).decode(errors="replace")
            return s if len(s) < 80 else s[:77] + "..."
        return v.tolist()[0] if hasattr(v, "tolist") else v
    except Exception as e:
        return str(e)


def gguf_part(key):
    p = os.path.join(G, FILES[key])
    r = GGUFReader(p)
    with open(p, "rb") as f:
        head = f.read(64)
    magic, ver, nt, nkv = struct.unpack("<4sIQQ", head[:24])
    fields = []
    for name, fl in r.fields.items():
        if name.startswith("GGUF."):
            continue
        nb = sum(int(x.nbytes) for x in fl.parts)
        fields.append({"key": name, "bytes": nb, "value": field_value(fl)})
    tok_bytes = sum(x["bytes"] for x in fields if x["key"].startswith("tokenizer."))
    data_start = min(t.data_offset for t in r.tensors)
    mix, read, total = {}, 0, 0
    table = []
    for t in r.tensors:
        ty = t.tensor_type.name
        m = mix.setdefault(ty, {"tensors": 0, "bytes": 0})
        m["tensors"] += 1
        m["bytes"] += int(t.n_bytes)
        total += int(t.n_bytes)
        if t.name != "token_embd.weight":
            read += int(t.n_bytes)
        if t.name.startswith(("blk.14.", "token_embd", "output")) or t.name in ("blk.0.attn_q.weight",):
            table.append({"name": t.name, "type": ty, "shape_stored": [int(x) for x in t.shape], "bytes": int(t.n_bytes),
                          "offset": int(t.data_offset)})
    # which layers keep Q6_K in a Q4_K_M file
    q6 = sorted({t.name.split(".", 2)[2] if t.name.startswith("blk.") else t.name for t in r.tensors if t.tensor_type.name == "Q6_K"})
    q6_layers = {}
    for t in r.tensors:
        if t.tensor_type.name == "Q6_K" and t.name.startswith("blk."):
            q6_layers.setdefault(t.name.split(".", 2)[2], []).append(int(t.name.split(".")[1]))
    per_layer = [0] * 28
    for t in r.tensors:
        if t.name.startswith("blk."):
            per_layer[int(t.name.split(".")[1])] += int(t.n_bytes)
    named = {t.name: int(t.n_bytes) for t in r.tensors if t.name in ("output.weight", "token_embd.weight", "output_norm.weight")}
    return {"layer_bytes": per_layer, "named_bytes": named, "file": FILES[key], "file_bytes": os.path.getsize(p), "first_bytes_hex": hexrows(head),
            "magic": magic.decode(), "version": ver, "tensor_count": nt, "kv_count": nkv,
            "header_bytes": data_start, "tokenizer_bytes": tok_bytes, "alignment": r.alignment,
            "fields_top": sorted(fields, key=lambda x: -x["bytes"])[:8],
            "fields_selected": [x for x in fields if x["key"] in ("general.architecture", "general.name", "general.file_type",
                                                                    "qwen2.context_length", "qwen2.block_count", "qwen2.embedding_length",
                                                                    "qwen2.feed_forward_length", "qwen2.attention.head_count",
                                                                    "qwen2.attention.head_count_kv", "general.quantization_version",
                                                                    "tokenizer.ggml.model", "tokenizer.chat_template",
                                                                    "tokenizer.ggml.eos_token_id", "general.alignment")],
            "n_fields": len(fields), "mix": mix, "bytes_total_tensors": total, "bytes_read_per_step": read,
            "table": table, "q6k_tensors": q6, "q6k_layers": q6_layers}


def f16(b):
    return float(np.frombuffer(b, dtype="<f2")[0])


def q4k_scale_min(j, q):
    if j < 4:
        return q[j] & 63, q[j + 4] & 63
    return (q[j + 4] & 0xF) | ((q[j - 4] >> 6) << 4), (q[j + 4] >> 4) | ((q[j] >> 6) << 4)


def blocks_part():
    # the bf16 original row from safetensors
    idx = json.load(open(os.path.join(SNAP, "model.safetensors.index.json")))["weight_map"][ROW_ST]
    p = os.path.join(SNAP, idx)
    with open(p, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        meta = json.loads(f.read(n))
        e = meta[ROW_ST]
        f.seek(8 + n + e["data_offsets"][0])
        raw = f.read(256 * 2)                                   # the first 256 values of row 0
    orig = bf16_to_f32(np.frombuffer(raw, dtype="<u2"))
    out = {"tensor_safetensors": ROW_ST, "tensor_gguf": ROW_GG, "shape_safetensors": e["shape"], "dtype": e["dtype"],
           "orig_first8": [round(float(x), 6) for x in orig[:8]], "orig_bf16_hex_first4": [f"{x:04x}" for x in np.frombuffer(raw[:8], dtype="<u2")]}
    # Q8_0: 34 bytes = fp16 scale d + 32 int8 codes; value = d * code
    r8 = GGUFReader(os.path.join(G, FILES["Q8_0"]))
    t8 = next(t for t in r8.tensors if t.name == ROW_GG)
    b8 = bytes(np.asarray(t8.data).reshape(-1).view(np.uint8)[:34])
    d = f16(b8[:2])
    codes = np.frombuffer(b8[2:34], dtype=np.int8).astype(np.float32)
    deq8 = d * codes
    lib8 = gguf.quants.dequantize(np.frombuffer(b8, dtype=np.uint8), QT.Q8_0).reshape(-1)
    o32 = orig[:32]
    out["q8_0"] = {"type": t8.tensor_type.name, "bytes_hex": hexrows(b8 + bytes(14), 3)[:3], "block_bytes": 34, "d": d,
                   "codes_first8": codes[:8].astype(int).tolist(), "codes_min": int(codes.min()), "codes_max": int(codes.max()),
                   "deq_first8": [round(float(x), 6) for x in deq8[:8]], "absmax_orig": round(float(np.abs(o32).max()), 6),
                   "d_times_127": round(d * 127, 6), "matches_gguf_py": bool(np.allclose(deq8, lib8)),
                   "max_abs_err": float(np.abs(deq8 - o32).max()), "rms_err": float(np.sqrt(np.mean((deq8 - o32) ** 2))),
                   "rms_orig": float(np.sqrt(np.mean(o32 ** 2))), "bits_per_weight": 34 * 8 / 32,
                   "orig32": [round(float(x), 6) for x in o32], "deq32": [round(float(x), 6) for x in deq8],
                   "codes32": codes.astype(int).tolist()}
    # Q4_K: 144 bytes = d (fp16) + dmin (fp16) + 12 bytes of 6-bit sub-block scales and mins + 128 bytes of 4-bit codes
    r4 = GGUFReader(os.path.join(G, FILES["Q4_K_M"]))
    t4 = next(t for t in r4.tensors if t.name == ROW_GG)
    b4 = bytes(np.asarray(t4.data).reshape(-1).view(np.uint8)[:144])
    D, DMIN = f16(b4[0:2]), f16(b4[2:4])
    sc = b4[4:16]
    qs = b4[16:144]
    y, subs = np.zeros(256, np.float32), []
    codes4 = np.zeros(256, np.int32)
    q = 0
    for j in range(0, 256, 64):
        is_ = j // 32
        s1, m1 = q4k_scale_min(is_, sc)
        s2, m2 = q4k_scale_min(is_ + 1, sc)
        lo = np.array([qs[q + l] & 0xF for l in range(32)])
        hi = np.array([qs[q + l] >> 4 for l in range(32)])
        y[j:j + 32] = D * s1 * lo - DMIN * m1
        y[j + 32:j + 64] = D * s2 * hi - DMIN * m2
        codes4[j:j + 32], codes4[j + 32:j + 64] = lo, hi
        subs += [{"scale6": int(s1), "min6": int(m1), "scale": D * s1, "min": DMIN * m1},
                 {"scale6": int(s2), "min6": int(m2), "scale": D * s2, "min": DMIN * m2}]
        q += 32
    lib4 = gguf.quants.dequantize(np.frombuffer(b4, dtype=np.uint8), QT.Q4_K).reshape(-1)
    out["q4_k"] = {"type": t4.tensor_type.name, "block_bytes": 144, "d": D, "dmin": DMIN, "scales_hex": sc.hex(" "),
                   "subblocks": subs, "codes_first8": codes4[:8].tolist(), "deq_first8": [round(float(x), 6) for x in y[:8]],
                   "matches_gguf_py": bool(np.allclose(y, lib4)), "max_abs_err": float(np.abs(y - orig).max()),
                   "rms_err": float(np.sqrt(np.mean((y - orig) ** 2))), "rms_orig": float(np.sqrt(np.mean(orig ** 2))),
                   "bits_per_weight": 144 * 8 / 256, "orig32": [round(float(x), 6) for x in orig[:32]],
                   "deq32": [round(float(x), 6) for x in y[:32]], "codes32": codes4[:32].tolist(),
                   "rms_err_first32": float(np.sqrt(np.mean((y[:32] - orig[:32]) ** 2))),
                   "max_abs_err_first32": float(np.abs(y[:32] - orig[:32]).max()),
                   "orig256": [round(float(x), 6) for x in orig], "deq256": [round(float(x), 6) for x in y],
                   "bytes144_hex": b4.hex(" ")}
    return out


if __name__ == "__main__":
    res = {"doc": __doc__, "safetensors": safetensors_part(), "gguf": {k: gguf_part(k) for k in FILES}, "blocks": blocks_part(),
           "gguf_py": getattr(gguf, "__version__", "llama.cpp b13525 tree")}
    s = json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    open(os.path.join(SRC, "runs", "l9_bytes.json"), "w").write(s)
    print("wrote runs/l9_bytes.json", len(s) // 1024, "KiB")

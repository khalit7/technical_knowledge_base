"""q8_kmax.py: how large are the numbers the KV cache stores? Section 5's check of why an fp8 e4m3 cache with a scale of
1.0 (largest storable value 448) breaks this model. The bf16 7B in Hugging Face transformers on GPU 0 reads the first
1,024-token window of each of the world's 8 long documents (the perplexity text); for every layer it records the keys
as the cache stores them (after the rotary position embedding) and the values: the largest size, the share of numbers
above 448. Also the largest key bias of each layer, read from the loaded weights. GPU 0 under the bench lock, about a minute. Writes runs/q8_kmax.json.
"""
import json, os, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S
from transformers import AutoModelForCausalLM, AutoTokenizer
import transformers.models.qwen2.modeling_qwen2 as Q2

E4M3_MAX = 448.0
M = S.MODEL_7B
REV = "a09a35458c702b33eeacc393d103063234e8bc28"
tok = AutoTokenizer.from_pretrained(M, revision=REV)
model = AutoModelForCausalLM.from_pretrained(M, revision=REV, dtype=torch.bfloat16).to("cuda:0").eval()
L = model.config.num_hidden_layers
stat = {i: {"k_max": 0.0, "k_over": 0, "k_n": 0, "v_max": 0.0, "v_over": 0, "v_n": 0} for i in range(L)}
calls = {"n": 0}
orig = Q2.apply_rotary_pos_emb


def rope(q, k, cos, sin, *a, **kw):
    qe, ke = orig(q, k, cos, sin, *a, **kw)
    i = calls["n"] % L
    calls["n"] += 1
    x = ke.float().abs()
    s = stat[i]
    s["k_max"] = max(s["k_max"], x.max().item())
    s["k_over"] += int((x > E4M3_MAX).sum().item())
    s["k_n"] += x.numel()
    return qe, ke


Q2.apply_rotary_pos_emb = rope


def vhook(i):
    def h(mod, inp, out):
        x = out.float().abs()
        s = stat[i]
        s["v_max"] = max(s["v_max"], x.max().item())
        s["v_over"] += int((x > E4M3_MAX).sum().item())
        s["v_n"] += x.numel()
    return h


for i, layer in enumerate(model.model.layers):
    layer.self_attn.v_proj.register_forward_hook(vhook(i))
docs = [json.loads(l)["prompt"] for l in open(os.path.join(WORLD, "workloads", "long_document.jsonl"))]
with torch.no_grad():
    for d in docs:
        ids = tok(d, add_special_tokens=False, return_tensors="pt")["input_ids"][:, :1024].to("cuda:0")
        calls["n"] = 0
        model(ids)
        assert calls["n"] == L, f"rotary hook saw {calls['n']} calls, expected {L}"
bias = {i: float(model.model.layers[i].self_attn.k_proj.bias.float().abs().max().item()) for i in range(L)}
out = {"doc": __doc__, "model": M, "revision": REV, "windows": len(docs), "tokens_per_window": 1024, "e4m3_max": E4M3_MAX,
       "layers": [dict(layer=i, k_bias_max=bias[i], k_over_share=stat[i]["k_over"] / stat[i]["k_n"],
                       v_over_share=stat[i]["v_over"] / stat[i]["v_n"], **{k: v for k, v in stat[i].items() if k.endswith("max")})
                  for i in range(L)]}
json.dump(out, open(os.path.join(SRC, "runs", "q8_kmax.json"), "w"), indent=1)
for r in out["layers"]:
    print(r["layer"], round(r["k_max"], 1), f"{r['k_over_share']:.5f}", round(r["v_max"], 1), round(r["k_bias_max"], 1))

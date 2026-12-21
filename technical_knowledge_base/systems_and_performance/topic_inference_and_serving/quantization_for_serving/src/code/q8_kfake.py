"""q8_kfake.py: which stored numbers break the fp8 e4m3 cache on this model? Section 5's test. The bf16 7B in Hugging Face
transformers on GPU 0 scores the first 1,024 tokens of each of the world's 8 long documents (perplexity over the 8 x 1,023
predicted tokens) while the keys (after the rotary position embedding, as the cache stores them) and/or the values of
chosen layers are rounded to fp8 e4m3 with a scale of 1.0 and back, as vLLM's cache does when the checkpoint has no
scales (kv_cache.py lines 118 to 122). Variants: nothing rounded; keys and values of every layer (the cache); keys only;
values only; keys of layers 0 and 27 only; keys of every layer but 0 and 27. Also, for layer 27's keys, the mean size of
the rounding error against the mean size of the key numbers. An emulation in transformers, not vLLM's kernels.
GPU 0 under the bench lock, about two minutes. Writes runs/q8_kfake.json.
"""
import json, math, os, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S
from transformers import AutoModelForCausalLM, AutoTokenizer
import transformers.models.qwen2.modeling_qwen2 as Q2

M = S.MODEL_7B
REV = "a09a35458c702b33eeacc393d103063234e8bc28"
tok = AutoTokenizer.from_pretrained(M, revision=REV)
model = AutoModelForCausalLM.from_pretrained(M, revision=REV, dtype=torch.bfloat16).to("cuda:0").eval()
L = model.config.num_hidden_layers
ALL = set(range(L))
VARIANTS = {"none": (set(), set()), "keys_and_values": (ALL, ALL), "keys": (ALL, set()), "values": (set(), ALL),
            "keys_layers_0_27": ({0, 27}, set()), "keys_but_0_27": (ALL - {0, 27}, set())}
cur = {"k": set(), "v": set(), "n": 0, "err": []}


def fp8(x):
    return x.to(torch.float8_e4m3fn).to(x.dtype)


orig = Q2.apply_rotary_pos_emb


def rope(q, k, cos, sin, *a, **kw):
    qe, ke = orig(q, k, cos, sin, *a, **kw)
    i = cur["n"] % L
    cur["n"] += 1
    if i in cur["k"]:
        kq = fp8(ke)
        if i == L - 1 and cur.get("measure"):
            cur["err"].append(((kq.float() - ke.float()).abs().mean().item(), ke.float().abs().mean().item()))
        ke = kq
    return qe, ke


Q2.apply_rotary_pos_emb = rope


def vhook(i):
    def h(mod, inp, out):
        return fp8(out) if i in cur["v"] else out
    return h


for i, layer in enumerate(model.model.layers):
    layer.self_attn.v_proj.register_forward_hook(vhook(i))
docs = [json.loads(l)["prompt"] for l in open(os.path.join(WORLD, "workloads", "long_document.jsonl"))]
ids_all = [tok(d, add_special_tokens=False, return_tensors="pt")["input_ids"][:, :1024].to("cuda:0") for d in docs]
res = {}
with torch.no_grad():
    for name, (ks, vs) in VARIANTS.items():
        cur.update(k=ks, v=vs, measure=(name == "keys"))
        nll, n = 0.0, 0
        for ids in ids_all:
            cur["n"] = 0
            logits = model(ids).logits[0, :-1].float()
            assert cur["n"] == L, cur["n"]
            lp = torch.log_softmax(logits, -1).gather(1, ids[0, 1:, None])[:, 0]
            nll += -lp.sum().item()
            n += lp.numel()
        res[name] = {"ppl": math.exp(nll / n), "tokens": n}
        print(name, round(res[name]["ppl"], 3), flush=True)
e = cur["err"]
out = {"doc": __doc__, "model": M, "revision": REV, "windows": len(docs), "tokens_per_window": 1024, "variants": res,
       "layer27_keys_mean_abs_error": sum(x[0] for x in e) / len(e), "layer27_keys_mean_abs": sum(x[1] for x in e) / len(e)}
json.dump(out, open(os.path.join(SRC, "runs", "q8_kfake.json"), "w"), indent=1)
print(out["layer27_keys_mean_abs_error"], out["layer27_keys_mean_abs"])

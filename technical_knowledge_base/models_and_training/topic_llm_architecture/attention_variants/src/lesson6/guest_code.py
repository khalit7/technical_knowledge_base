"""guest_code.py: the lines of section 3, run on the guest's first layer (Qwen2.5-0.5B-Instruct, float32, CPU) on lesson 0's sentence,
against the layer's own output -> out/guest_code.json (the shapes printed, the token count, the largest difference).
  python guest_code.py   (CPU, about 20 s)"""
import json, os, torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer
H = os.path.dirname(os.path.abspath(__file__)); torch.set_grad_enabled(False); torch.set_num_threads(4)
N = "Qwen/Qwen2.5-0.5B-Instruct"; tk = AutoTokenizer.from_pretrained(N, local_files_only=True)
m = AutoModelForCausalLM.from_pretrained(N, local_files_only=True, dtype=torch.float32, attn_implementation="eager").eval()
ids = tk("The dog wanted the bone, so Tim threw the", return_tensors="pt").input_ids; T = ids.shape[1]
a = m.model.layers[0].self_attn; got = {}
hk = a.register_forward_hook(lambda mo, i, o: got.__setitem__("out", o[0]))
hp = a.register_forward_pre_hook(lambda mo, args, kw: got.__setitem__("x", kw.get("hidden_states", args[0] if args else None)) or got.__setitem__("pe", kw.get("position_embeddings")), with_kwargs=True)
m(ids); hk.remove(); hp.remove()
x = got["x"]; cos, sin = got["pe"]
rot = lambda t: torch.cat([-t[..., t.shape[-1] // 2:], t[..., :t.shape[-1] // 2]], -1)
q = (x @ a.q_proj.weight.T + a.q_proj.bias).view(1, T, 14, 64).transpose(1, 2); sh = dict(q=list(q.shape))
k = (x @ a.k_proj.weight.T + a.k_proj.bias).view(1, T, 2, 64).transpose(1, 2); sh["k"] = list(k.shape)
v = (x @ a.v_proj.weight.T + a.v_proj.bias).view(1, T, 2, 64).transpose(1, 2); sh["v"] = list(v.shape)
c_, s_ = cos[:, None], sin[:, None]; q = q * c_ + rot(q) * s_; k = k * c_ + rot(k) * s_      # RoPE (lesson 5), transformers' convention
k = k.repeat_interleave(7, dim=1); sh["k_repeated"] = list(k.shape); v = v.repeat_interleave(7, dim=1)
y = F.scaled_dot_product_attention(q, k, v, is_causal=True); sh["y"] = list(y.shape)
out = a.o_proj(y.transpose(1, 2).reshape(1, T, 896))
res = dict(text="The dog wanted the bone, so Tim threw the", tokens=T, shapes=sh, max_abs_diff=float((out - got["out"]).abs().max()), out_size=float(got["out"].abs().max()))
json.dump(res, open(os.path.join(H, "out/guest_code.json"), "w"), indent=1); print(res)

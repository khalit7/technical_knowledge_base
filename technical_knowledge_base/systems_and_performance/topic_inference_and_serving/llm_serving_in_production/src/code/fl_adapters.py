"""fl_adapters.py: N random LoRA adapters for the 7B in the PEFT layout, for measuring what serving them costs (not trained: they
change the answer, they do not improve it). Rank 16 on the query, key, value and output projections of all 28 layers.
usage: python fl_adapters.py <out dir> [N]"""
import json, os, sys, torch
from safetensors.torch import save_file
out, N, R, L = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 32, 16, 28
shapes = {"q_proj": (3584, 3584), "k_proj": (512, 3584), "v_proj": (512, 3584), "o_proj": (3584, 3584)}      # out, in
for k in range(N):
    g = torch.Generator().manual_seed(k); t = {}
    for l in range(L):
        for m, (o, i) in shapes.items():
            p = f"base_model.model.model.layers.{l}.self_attn.{m}."
            t[p + "lora_A.weight"] = (torch.randn(R, i, generator=g) / i ** .5).to(torch.bfloat16).contiguous()
            t[p + "lora_B.weight"] = (torch.randn(o, R, generator=g) * .02).to(torch.bfloat16).contiguous()
    d = os.path.join(out, f"a{k}"); os.makedirs(d, exist_ok=True); save_file(t, os.path.join(d, "adapter_model.safetensors"))
    json.dump({"base_model_name_or_path": "Qwen/Qwen2.5-7B-Instruct", "peft_type": "LORA", "task_type": "CAUSAL_LM", "r": R, "lora_alpha": 32, "lora_dropout": 0.0, "bias": "none", "target_modules": list(shapes), "fan_in_fan_out": False, "inference_mode": True}, open(os.path.join(d, "adapter_config.json"), "w"), indent=1)
print(N, "adapters;", sum(v.numel() for v in t.values()), "numbers each,", os.path.getsize(os.path.join(d, "adapter_model.safetensors")), "bytes a file")

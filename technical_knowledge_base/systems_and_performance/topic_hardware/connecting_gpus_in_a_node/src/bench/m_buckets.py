"""m_buckets.py: DDP's bucket assignment for the 0.5B guest, from PyTorch's own bucketing function (CPU only, no GPU, no run of DDP).

  ~/kb_data/hardware/venv/bin/python m_buckets.py      # seconds
DDP (PyTorch 2.x) first buckets the parameters in reverse registration order with caps [1 MiB, 25 MiB]
(dist._DEFAULT_FIRST_BUCKET_BYTES, then bucket_cap_mb) and, after the first step, rebuilds them in the order the gradients
became ready, with the same caps. The first order is computed here on meta tensors of the model's shapes. Inferred, not logged
from the traced run. Writes ../runs/l8_buckets.json.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../src/world")))
import torch, torch.distributed as dist
import token_lib as TL
from transformers import AutoConfig, AutoModelForCausalLM

cfg = AutoConfig.from_pretrained(TL.snapshot("qwen0.5b"))
with torch.device("meta"):
    m = AutoModelForCausalLM.from_config(cfg, dtype=torch.bfloat16)
ps = [p for p in m.parameters() if p.requires_grad]   # tied: the embedding table appears once
caps = [dist._DEFAULT_FIRST_BUCKET_BYTES, 25 * 2 ** 20]
out = {"tied": bool(cfg.tie_word_embeddings), "n_params": len(ps), "grad_bytes": sum(p.numel() * 2 for p in ps), "caps": caps}
for name, order in (("reverse_registration", ps[::-1]),):
    res = dist._compute_bucket_assignment_by_size(order, caps, [False] * len(order))
    idx = res[0] if isinstance(res, tuple) else res
    sizes = [sum(order[i].numel() * 2 for i in b) for b in idx]
    out[name] = {"buckets": len(sizes), "mb": [round(s / 1e6, 1) for s in sizes]}
json.dump(out, open(os.path.join(HERE, "../runs/l8_buckets.json"), "w"), indent=1)
print(json.dumps(out)[:600])

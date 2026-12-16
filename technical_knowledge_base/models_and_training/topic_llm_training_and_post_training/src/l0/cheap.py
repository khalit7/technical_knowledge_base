"""cheap.py: lesson 0 section 7's arithmetic on robin (CPU, no training): bytes of its weights at four precisions and
the trainable numbers of a rank-8 LoRA on every linear layer of its blocks. Builds robin from the world's common.py
(tied embeddings counted once) and counts the matrices it really has.

  cd src/world && OMP_NUM_THREADS=4 nice -n 15 $P ../l0/cheap.py       (writes ../l0/cheap.json)
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "world"))
import torch.nn as nn
import common as C

m = C.build("robin", device="cpu")
N = sum(p.numel() for p in m.parameters())
rank = 8
lin = [(n, mod.in_features, mod.out_features) for n, mod in m.named_modules()
       if isinstance(mod, nn.Linear) and "blocks" in n.split(".")]      # q, k, v, o, up, down in each of the 8 blocks
lora = sum(rank * (i + o) for _, i, o in lin)
out = {"params": N, "bytes": {"fp32": 4 * N, "bf16": 2 * N, "int8": N, "int4": N // 2},
       "int4_group64_fp16_scales_bytes": 2 * (N // 64),
       "lora_rank": rank, "lora_matrices": len(lin), "lora_shapes": sorted({(i, o) for _, i, o in lin}),
       "lora_trainable": lora, "lora_share": round(lora / N, 4)}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cheap.json"), "w"), indent=1)

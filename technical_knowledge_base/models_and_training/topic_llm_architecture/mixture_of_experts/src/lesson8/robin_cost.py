"""robin_cost.py: where robin's work per token goes (CPU). Counts the multiply-adds of one forward pass over a full window of 256 tokens
with torch's FlopCounterMode, split by part (feed-forward layers, attention's four tables, attention's scores and weighted sums, the output
layer), and checks the split against the count by hand. -> out/robin_cost.json"""
import json, os, sys
import torch
from torch.utils.flop_counter import FlopCounterMode
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
torch.set_num_threads(4)
m = C.load("robin-base", device="cpu").float()
T = 256
x = torch.from_numpy(C.load_bin("val")[:T].astype("int64"))[None]
with FlopCounterMode(display=False) as fc, torch.no_grad():
    m(x)
tot = fc.get_total_flops(); per = fc.get_flop_counts()
def mod(name): return sum(v for k, v in per.get(name, {}).items())
ffn = sum(mod(f"GPT.blocks.{i}.ffn") for i in range(8))
attn = sum(mod(f"GPT.blocks.{i}.mix") for i in range(8))
head = mod("GPT.lm_head")
D, F, L, V = 512, 2048, 8, m.lm_head.weight.shape[0]
hand = dict(ffn=2 * 2 * D * F * L * T, attn_tables=2 * 4 * D * D * L * T, attn_scores=2 * 2 * D * L * T * (T + 1) // 2, head=2 * D * V * T)
out = dict(tokens=T, total_flops=tot, ffn_flops=ffn, attn_flops=attn, head_flops=head, other=tot - ffn - attn - head,
           ffn_share=round(ffn / tot, 4), attn_share=round(attn / tot, 4), head_share=round(head / tot, 4), hand=hand,
           note="FlopCounterMode counts 2 FLOPs per multiply-add of matrix products; attention's scores here are computed for the whole 256 x 256 "
                "square by scaled_dot_product_attention, so the counter counts the masked half too")
out["per_token"] = dict(ffn=ffn // T, attn=attn // T, head=head // T, total=tot // T)
json.dump(out, open(os.path.join(H, "out/robin_cost.json"), "w"), indent=1); print(json.dumps(out, indent=1))

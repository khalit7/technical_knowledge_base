"""sparrow with document masks and reset positions (lesson 18's packing arms).

The world's Sparrow is used unchanged for the plain causal path (eval, arms a and b). DocSparrow adds one more path:
forward(idx, seg) where seg[b, t] is the segment (document) id of input position t. Attention is allowed only from a
position to earlier-or-same positions of the SAME segment, and rotary positions restart at 0 at each segment's start.
Two attention back ends: flex_attention with a block mask (GPU, skips blocks that are fully masked) and SDPA with a
boolean mask (any device; used to check flex on CPU and GPU)."""
import os, sys
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import torch, torch.nn.functional as F
from sparrow import Sparrow, SparrowConfig, rope


def positions(seg):
    """seg: B, T ints. Position of each token inside its segment (0 at the segment's first token)."""
    B, T = seg.shape
    ar = torch.arange(T, device=seg.device).expand(B, T)
    start = torch.ones_like(seg, dtype=torch.bool)
    start[:, 1:] = seg[:, 1:] != seg[:, :-1]
    return ar - torch.cummax(torch.where(start, ar, torch.zeros_like(ar)), 1).values


def block_mask_for(seg):
    from torch.nn.attention.flex_attention import create_block_mask
    B, T = seg.shape
    def same_doc_causal(b, h, q, kv):
        return (q >= kv) & (seg[b, q] == seg[b, kv])
    return create_block_mask(same_doc_causal, B, None, T, T, device=seg.device)


def bool_mask_for(seg):
    T = seg.shape[1]
    causal = torch.ones(T, T, dtype=torch.bool, device=seg.device).tril()
    return (causal[None] & (seg[:, :, None] == seg[:, None, :]))[:, None]          # B, 1, T, T


class DocSparrow(Sparrow):
    def forward(self, idx, seg=None, mask=None, backend="flex"):
        if seg is None:
            return super().forward(idx)                                            # the world's path, unchanged
        B, T = idx.shape
        pos = positions(seg)
        cos, sin = self.cos[pos][:, None], self.sin[pos][:, None]                  # B, 1, T, hd/2
        x = self.emb(idx)
        for blk in self.blocks:
            D = x.shape[-1]
            q, k, v = blk.qkv(blk.n1(x)).view(B, T, 3, blk.h, blk.hd).permute(2, 0, 3, 1, 4)
            q, k = rope(q, cos, sin), rope(k, cos, sin)
            if backend == "flex":
                from torch.nn.attention.flex_attention import flex_attention
                a = flex_attention(q, k, v, block_mask=mask)
            else:
                a = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
            x = x + blk.out(a.transpose(1, 2).reshape(B, T, D))
            g, u = blk.up(blk.n2(x)).chunk(2, -1)
            x = x + blk.down(F.silu(g) * u)
        return self.norm(x) @ self.emb.weight.T

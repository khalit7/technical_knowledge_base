"""model.py: Qwen2.5-0.5B-Instruct in plain PyTorch, the toy server's model (README.md, "The toy server").

A decoder-only transformer written out so every line can be read: embeddings, 24 blocks (RMSNorm, attention with rotary
positions and 2 key-value heads shared by 14 query heads, RMSNorm, SwiGLU feed-forward), a final RMSNorm, and the output
layer, which reuses the embedding table (tied). The weights are the published ones, read from the safetensors file.

forward(ids, pos, cache, mask) runs new tokens for a batch of requests:
  ids, pos  [requests, new tokens]: the new tokens and their positions in each sequence (0, 1, 2, ...)
  cache     where each layer's keys and values live between steps (kv_cache.py): None recomputes everything
  mask      [requests, 1, new tokens, keys]: which keys each new token may attend to (None: causal, one request)
It returns the logits of each request's LAST new token, [requests, vocabulary]: all a generator needs.
"""
import json, math, os
import torch, torch.nn.functional as F
from safetensors.torch import load_file
from huggingface_hub import snapshot_download

NAME, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"


class Qwen2:
    def __init__(self, dtype=torch.bfloat16, device="cuda"):
        path = snapshot_download(NAME, revision=REV, local_files_only=True)
        c = json.load(open(os.path.join(path, "config.json")))
        self.layers, self.heads, self.kv_heads = c["num_hidden_layers"], c["num_attention_heads"], c["num_key_value_heads"]
        self.hd = c["hidden_size"] // self.heads                          # head size: 896 / 14 = 64
        self.eps, self.dtype, self.device = c["rms_norm_eps"], dtype, device
        self.w = {k: v.to(device, dtype) for k, v in load_file(os.path.join(path, "model.safetensors")).items()}
        self.inv_freq = 1.0 / (c["rope_theta"] ** (torch.arange(0, self.hd, 2, device=device).float() / self.hd))

    def norm(self, x, weight):                                            # RMSNorm, computed in float32
        x32 = x.float()
        return weight * (x32 * torch.rsqrt(x32.pow(2).mean(-1, keepdim=True) + self.eps)).to(x.dtype)

    def rope(self, x, pos):                                               # x [b, heads, n, hd]; pos [b, n]
        f = pos.float()[..., None] * self.inv_freq                        # angle = position x frequency, [b, n, hd/2]
        emb = torch.cat([f, f], dim=-1)[:, None]                          # [b, 1, n, hd]
        cos, sin = emb.cos().to(x.dtype), emb.sin().to(x.dtype)
        x1, x2 = x[..., : self.hd // 2], x[..., self.hd // 2:]
        return x * cos + torch.cat([-x2, x1], dim=-1) * sin               # rotate each pair of dimensions

    def proj(self, h, name, heads):                                       # a linear layer, then split into heads
        p = h @ self.w[name + ".weight"].T + self.w[name + ".bias"]
        return p.view(h.shape[0], h.shape[1], heads, self.hd).transpose(1, 2)   # [b, heads, n, hd]

    def attention(self, i, h, pos, cache, mask):
        p = f"model.layers.{i}.self_attn."
        q = self.rope(self.proj(h, p + "q_proj", self.heads), pos)
        k = self.rope(self.proj(h, p + "k_proj", self.kv_heads), pos)
        v = self.proj(h, p + "v_proj", self.kv_heads)
        if cache is not None:                    # keep this layer's new keys and values; get back all of them so far
            k, v = cache.update(i, k, v)
        rep = self.heads // self.kv_heads        # 7 query heads share each key-value head
        k, v = k.repeat_interleave(rep, 1), v.repeat_interleave(rep, 1)
        if mask is None:                         # one request: each new token sees the cache and the new tokens before it
            n, t = q.shape[2], k.shape[2]
            mask = torch.ones(n, t, dtype=torch.bool, device=q.device).tril(t - n)
        o = F.scaled_dot_product_attention(q, k, v, attn_mask=mask, scale=1 / math.sqrt(self.hd))
        b, n = h.shape[0], h.shape[1]
        return o.transpose(1, 2).reshape(b, n, self.heads * self.hd) @ self.w[p + "o_proj.weight"].T

    def mlp(self, i, h):                                                  # SwiGLU feed-forward
        p = f"model.layers.{i}.mlp."
        gate, up = F.silu(h @ self.w[p + "gate_proj.weight"].T), h @ self.w[p + "up_proj.weight"].T
        return (gate * up) @ self.w[p + "down_proj.weight"].T

    @torch.inference_mode()
    def forward(self, ids, pos, cache=None, mask=None):
        x = self.w["model.embed_tokens.weight"][ids]                      # look up one row per token, [b, n, d]
        for i in range(self.layers):
            p = f"model.layers.{i}."
            x = x + self.attention(i, self.norm(x, self.w[p + "input_layernorm.weight"]), pos, cache, mask)
            x = x + self.mlp(i, self.norm(x, self.w[p + "post_attention_layernorm.weight"]))
        x = self.norm(x[:, -1], self.w["model.norm.weight"])              # only the last position needs logits
        return x @ self.w["model.embed_tokens.weight"].T                  # tied: the output layer is the embedding table

"""Stage ii: generate one request WITH a KV cache (README.md, "The toy server"; lesson 1).

Prefill: run the whole prompt once, keeping every layer's keys and values. Decode: each step runs only the newest
token, which attends to the cached keys and values. A decode step now costs about the same at token 10 as at token 500:
it reads every weight once, plus a cache that grows by 12 KiB per token (24 layers x 2 x 2 heads x 64 x 2 bytes).
"""
import torch
from kv_cache import GrowingCache


def generate(model, prompt_ids, max_new, eos=None, on_token=None):
    cache = GrowingCache(model.layers)
    dev = model.device
    logits = model.forward(torch.tensor([prompt_ids], device=dev),                       # prefill: the whole prompt
                           torch.arange(len(prompt_ids), device=dev)[None], cache)
    out = []
    for step in range(max_new):
        nxt = int(logits[0].argmax())
        out.append(nxt)
        if on_token:
            on_token(nxt)                                                                 # stream it out
        if (eos is not None and nxt in eos) or step == max_new - 1:
            break
        pos = torch.tensor([[len(prompt_ids) + step]], device=dev)
        logits = model.forward(torch.tensor([[nxt]], device=dev), pos, cache)            # decode: ONE new token
    return out

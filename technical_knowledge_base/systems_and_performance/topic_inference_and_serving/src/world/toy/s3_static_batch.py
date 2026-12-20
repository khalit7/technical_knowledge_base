"""Stage iii: static batching with padding (README.md, "The toy server"; lessons 0 and 3).

Several requests run as ONE batch: each step reads the weights once for all of them. But the batch is fixed when it
starts. Prompts of different lengths are padded on the left to the longest, and the batch runs until its LONGEST answer
is done: a request that wanted 16 tokens keeps a row busy (computing tokens nobody wants) until the 256-token one ends,
and a request that arrives meanwhile waits for the whole batch. Returns the outputs and how many slots were wasted.
"""
import torch
from kv_cache import GrowingCache


def generate(model, prompts, max_new, eos=None):
    """prompts: list of token-id lists; max_new: list of wanted lengths (one per request)."""
    b, longest, dev = len(prompts), max(len(p) for p in prompts), model.device
    pad = torch.tensor([longest - len(p) for p in prompts], device=dev)                  # left padding per row
    ids = torch.tensor([[0] * (longest - len(p)) + list(p) for p in prompts], device=dev)
    pos = (torch.arange(longest, device=dev)[None] - pad[:, None]).clamp(min=0)          # real tokens start at 0
    keys = torch.arange(longest, device=dev)
    # a token sees earlier real tokens of its own row (never padding); a padding token sees only itself (no empty rows)
    mask = (keys[None, None] <= keys[None, :, None]) & (keys[None, None] >= pad[:, None, None])
    mask = (mask | torch.eye(longest, dtype=torch.bool, device=dev)[None])[:, None]       # [b, 1, longest, longest]
    cache = GrowingCache(model.layers)
    logits = model.forward(ids, pos, cache, mask)                                         # prefill the whole batch
    outs, done = [[] for _ in prompts], [False] * b
    steps = max(max_new)
    for step in range(steps):                                     # the batch runs until its longest answer is done
        nxt = logits.argmax(-1)
        for r in range(b):
            if not done[r]:
                outs[r].append(int(nxt[r]))
                done[r] = len(outs[r]) >= max_new[r] or (eos is not None and outs[r][-1] in eos)
        if all(done) or step == steps - 1:
            break
        t = longest + step + 1                                    # keys after this step
        mask = (torch.arange(t, device=dev)[None] >= pad[:, None])[:, None, None]         # [b, 1, 1, t]
        logits = model.forward(nxt[:, None], (pos[:, -1:] + step + 1), cache, mask)      # every row, finished or not
    computed = b * (step + 1)
    useful = sum(len(o) for o in outs)
    return outs, {"steps": step + 1, "computed_out_slots": computed, "useful_out_tokens": useful,
                  "out_slot_waste": 1 - useful / computed, "prompt_pad_waste": 1 - sum(len(p) for p in prompts) / (b * longest)}

"""Stage i: generate one request with NO cache (README.md, "The toy server"; lesson 0 and lesson 1).

Every new token re-runs the whole sequence so far, prompt included: step t processes prompt + t tokens, so a step gets
slower as the answer grows, and most of the work recomputes keys and values the previous step already had.
"""
import torch


def generate(model, prompt_ids, max_new, eos=None):
    ids = list(prompt_ids)
    out = []
    for _ in range(max_new):
        t = torch.tensor([ids], device=model.device)                  # the WHOLE sequence, every step
        pos = torch.arange(len(ids), device=model.device)[None]
        logits = model.forward(t, pos)                                # [1, vocabulary]: scores for the next token
        nxt = int(logits[0].argmax())                                 # greedy: take the highest score
        out.append(nxt)
        ids.append(nxt)
        if eos is not None and nxt in eos:
            break
    return out

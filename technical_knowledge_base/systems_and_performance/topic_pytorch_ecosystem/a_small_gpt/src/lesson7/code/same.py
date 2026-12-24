import torch
from gpt import GPT
from gpt2 import empty_gpt2
from page import batch

NAMES = {"tok": "transformer.wte", "pos": "transformer.wpe",
         "blocks": "transformer.h", "ln_f": "transformer.ln_f",
         "head": "lm_head", "ln1": "ln_1", "ln2": "ln_2",
         "qkv": "c_attn", "fc": "c_fc", "proj": "c_proj"}


def reference(model, V):
    theirs = empty_gpt2(V)                 # GPT-2's code
    copy = {}
    for name, t in model.state_dict().items():
        parts = [NAMES.get(part, part) for part in name.split(".")]
        name = ".".join(parts)
        if "c_" in name and name.endswith("weight"):
            t = t.T                              # they store (in, out)
        copy[name] = t
    print(theirs.load_state_dict(copy))    # our numbers
    return theirs


@torch.no_grad()
def largest_difference(model, x, V=43):
    theirs = reference(model, V)
    for dtype in (torch.float32, torch.float64):
        gap = model.to(dtype)(x) - theirs.to(dtype)(x).logits
        print(dtype, f"{gap.abs().max().item():.1e}")


if __name__ == "__main__":
    torch.manual_seed(0)
    model = GPT(V=43)
    largest_difference(model, batch(0)[0])

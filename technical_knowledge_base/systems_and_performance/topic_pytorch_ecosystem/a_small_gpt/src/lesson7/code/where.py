import torch
from gpt import GPT
from page import batch
from same import reference

torch.manual_seed(0)
model, x = GPT(V=43), batch(0)[0]
with torch.no_grad():
    theirs = reference(model, 43)(x, output_hidden_states=True).hidden_states
    h = model.tok(x) + model.pos(torch.arange(64))
    print("after the look-up", f"{(h - theirs[0]).abs().max().item():.1e}")
    for i in range(3):
        h = model.blocks[i](h)
        print("after block", i + 1, "   ", f"{(h - theirs[i + 1]).abs().max().item():.1e}")

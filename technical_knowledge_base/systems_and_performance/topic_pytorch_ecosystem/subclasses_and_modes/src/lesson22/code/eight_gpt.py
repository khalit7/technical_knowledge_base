import copy
import torch
from int8weight import Int8Weight, to_int8
from model import GPTConfig, get_batch, make_model

torch.set_num_threads(4)
config = GPTConfig()
large = make_model(config)
large.load_state_dict(torch.load("gpt.pt"))
eight = copy.deepcopy(large)
for block in eight.blocks:                 # 4 blocks, 4 layers in each
    for layer in (block.attn.qkv, block.attn.proj,
                  block.mlp.fc, block.mlp.proj):
        to_int8(layer)


def real_bytes(model):                    # not what the shell says
    total = 0
    for p in model.parameters():
        parts = [p]
        if isinstance(p, Int8Weight):
            parts = [p.small, p.scale]
        total += sum(t.nbytes for t in parts)
    return total


apart, same, losses = 0.0, 0, []
with torch.no_grad():
    for step in range(20):                # 20 batches of 512 places
        x, y = get_batch(config, step)
        a, loss_a = large(x, y)
        b, loss_b = eight(x, y)
        apart = max(apart, (a - b).abs().max().item())
        same += (a.argmax(-1) == b.argmax(-1)).sum().item()
        losses.append([loss_a.item(), loss_b.item()])
print(f"{real_bytes(large):,} bytes, {real_bytes(eight):,} bytes")
average = torch.tensor(losses).mean(0)
print(f"loss {average[0]:.4f}, {average[1]:.4f}")
print(f"scores at most {apart:.2f} apart;",
      f"largest score {a.abs().max():.1f}")
print(f"same first choice at {same:,} of {20 * 512:,} places")

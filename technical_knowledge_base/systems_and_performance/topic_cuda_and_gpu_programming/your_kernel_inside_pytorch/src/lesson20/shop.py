import torch
from build import load_mine

load_mine("shop", "shop.cu")
scale = torch.ops.shop.scale


def back(ctx, g):
    return g, None


torch.library.register_autograd("shop::scale", back)
torch.library.register_fake("shop::scale")(lambda x, f: torch.empty_like(x))

x = torch.arange(8.0, device="cuda").view(2, 4)
print(torch.equal(scale(x, 0.5), x * 0.5))

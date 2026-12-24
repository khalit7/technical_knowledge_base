import torch
import torch.nn as nn
import torch.nn.functional as F


class AttentionByHand(nn.Module):
    def __init__(self, C, H, places=64):
        super().__init__()
        self.H = H
        self.qkv = nn.Linear(C, 3 * C)
        self.proj = nn.Linear(C, C)
        may_look = torch.ones(places, places, dtype=torch.bool).tril()
        self.may_look = nn.Buffer(may_look, persistent=False)

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)
        q = q.view(B, T, self.H, C // self.H).transpose(1, 2)
        k = k.view(B, T, self.H, C // self.H).transpose(1, 2)
        v = v.view(B, T, self.H, C // self.H).transpose(1, 2)
        fit = q @ k.transpose(2, 3) / (C // self.H) ** 0.5  # (B,H,T,T)
        fit = fit.masked_fill(~self.may_look[:T, :T], float("-inf"))
        y = fit.softmax(dim=-1) @ v  # (B,H,T,64)
        return self.proj(y.transpose(1, 2).reshape(B, T, C))


if __name__ == "__main__":
    from gpt import Attention
    torch.manual_seed(0)
    one_call, by_hand = Attention(256, 4), AttentionByHand(256, 4)
    print(by_hand.load_state_dict(one_call.state_dict()))
    x = torch.randn(2, 10, 256)
    print((one_call(x) - by_hand(x)).abs().max().item())
    print([name for name, _ in by_hand.named_buffers()])
    print(by_hand.may_look[:4, :4])

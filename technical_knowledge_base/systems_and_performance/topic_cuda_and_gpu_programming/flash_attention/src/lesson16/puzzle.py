import torch
import torch.nn.functional as F

# the GPT's batch: 8 windows, 4 heads of 64 numbers; but 4,096 places in place of 64
q, k, v = torch.randn(3, 8, 4, 4096, 64, device="cuda", dtype=torch.bfloat16)
later = torch.ones(4096, 4096, dtype=torch.bool, device="cuda").triu(1)


def written_out():
    scores = (q @ k.transpose(2, 3) / 8).masked_fill(later, float("-inf"))
    return scores.softmax(-1) @ v


def one_call():
    return F.scaled_dot_product_attention(q, k, v, is_causal=True)


def judge(name, f):
    before, after = (torch.cuda.Event(enable_timing=True) for _ in range(2))
    ms = []
    for _ in range(41):  # 20 to warm up, 21 that count
        before.record()
        out = f()
        after.record()
        after.synchronize()
        ms.append(before.elapsed_time(after))
        del out
    torch.cuda.reset_peak_memory_stats()
    start = torch.cuda.memory_allocated()
    out = f()
    room = torch.cuda.max_memory_allocated() - start
    print(f"{name:12} {sorted(ms[20:])[10] * 1000:5.0f} us, {room / 1e6:5.0f} MB of new memory")
    return out


a = judge("written out", written_out)
b = judge("one call", one_call)
print(f"largest difference {(a - b).abs().max().item():.3f}")

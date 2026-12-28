# scale, mask and softmax of lesson 13, as three lines of PyTorch
import math
import time
import torch

later = torch.ones(64, 64, dtype=torch.bool, device="cuda").triu(1)   # True: hidden

def shares(scores):
    fit = scores * 0.125
    fit = fit.masked_fill(later, -math.inf)
    return fit.softmax(-1)

if __name__ == "__main__":
    torch.manual_seed(0)
    scores = torch.randn(32768, 64, 64, device="cuda")                # 2,097,152 rows of 64
    shares(scores)                                                    # the card is awake now
    torch.cuda.synchronize()
    fast = torch.compile(shares)
    for call in (1, 2, 3):
        start = time.perf_counter()
        result = fast(scores)
        torch.cuda.synchronize()
        print(f"call {call}: {1000 * (time.perf_counter() - start):8.1f} ms")
    right = shares(scores[:4096].double())
    print(f"largest difference from 64 bits: {(result[:4096] - right).abs().max().item():.1e}")

"""kv_cache.py: where the keys and values of earlier tokens live between decode steps (README.md, "The toy server").

model.forward calls cache.update(layer, k, v) with the NEW tokens' keys and values, [requests, kv heads, new tokens,
head size], and gets back ALL the keys and values each request's new tokens may attend to.

  GrowingCache  one tensor per layer that grows by concatenation: for one request (stage ii) or a fixed, padded batch
                (stage iii). Simple, but every step copies the whole cache into a new, longer tensor.
  SlotCache     a table allocated once: max_requests rows of max_len positions per layer. Each running request owns a
                row (a "slot") and writes its new key and value in place (stage iv, continuous batching). Every slot
                reserves max_len positions whether its request uses them or not: the waste lesson 4's pages remove.
"""
import torch


class GrowingCache:
    def __init__(self, layers):
        self.k, self.v = [None] * layers, [None] * layers

    def update(self, i, k, v):
        if self.k[i] is not None:
            k, v = torch.cat([self.k[i], k], dim=2), torch.cat([self.v[i], v], dim=2)
        self.k[i], self.v[i] = k, v
        return k, v

    def length(self):
        return 0 if self.k[0] is None else self.k[0].shape[2]


class SlotCache:
    def __init__(self, layers, kv_heads, head_size, max_requests, max_len, dtype, device):
        shape = (max_requests, kv_heads, max_len, head_size)
        self.k = [torch.zeros(shape, dtype=dtype, device=device) for _ in range(layers)]
        self.v = [torch.zeros(shape, dtype=dtype, device=device) for _ in range(layers)]
        self.free = list(range(max_requests))[::-1]           # slots not in use
        self.max_len = max_len
        self.slots = self.lens = None                         # set by the engine before each decode step

    def bytes(self):
        return sum(t.numel() * t.element_size() for t in self.k + self.v)

    def fill(self, slot, grown):
        """Copy a request's prefilled cache (a GrowingCache of one request) into its slot."""
        n = grown.length()
        for i in range(len(self.k)):
            self.k[i][slot, :, :n], self.v[i][slot, :, :n] = grown.k[i][0], grown.v[i][0]

    def update(self, i, k, v):                                # one new token per running request
        self.k[i][self.slots, :, self.lens] = k[:, :, 0]      # write it at each request's next position
        self.v[i][self.slots, :, self.lens] = v[:, :, 0]
        t = int(self.lens.max()) + 1                          # attend over the longest running request's length
        return self.k[i][self.slots, :, :t], self.v[i][self.slots, :, :t]

"""paged_cache.py: the toy server's KV cache in pages (lesson 4). Same interface as the world's toy SlotCache
(src/world/toy/kv_cache.py): model.forward calls cache.update(layer, k, v) with each running request's ONE new key and
value and gets back every key and value that request may attend to.

The memory is one pool per layer of `blocks` blocks of `bs` token positions. A request owns a list of block numbers, its
block table; position p of the request lives in block table[p // bs] at offset p % bs. Blocks are handed out one at a
time as the request grows and go back to the free list when it ends, so the only room a request holds and does not use
is the rest of its last block.
"""
import torch


class PagedCache:
    def __init__(self, layers, kv_heads, head_size, blocks, bs, dtype, device):
        shape = (blocks, kv_heads, bs, head_size)                     # the pool: [blocks, kv heads, block size, head size]
        self.k = [torch.zeros(shape, dtype=dtype, device=device) for _ in range(layers)]
        self.v = [torch.zeros(shape, dtype=dtype, device=device) for _ in range(layers)]
        self.block_size, self.free = bs, list(range(blocks))[::-1]            # free block numbers (a stack)
        self.tables = self.lens = None                                # set by the engine before each decode step

    def bytes(self):
        return sum(t.numel() * t.element_size() for t in self.k + self.v)

    def blocks_for(self, n):                                          # blocks needed to hold n positions
        return -(-n // self.block_size)

    def fill(self, table, grown):
        """Copy a request's prefilled keys and values (a GrowingCache of one request) into the blocks of its table."""
        n = grown.length()
        for i in range(len(self.k)):
            for j, b in enumerate(table):
                a, z = j * self.block_size, min(n, (j + 1) * self.block_size)
                if a < z:
                    self.k[i][b, :, : z - a], self.v[i][b, :, : z - a] = grown.k[i][0, :, a:z], grown.v[i][0, :, a:z]

    def update(self, i, k, v):                                        # one new token per running request
        p = self.lens                                                 # its position in each request
        bs = self.block_size                                          # positions per block (64 in this lesson's runs)
        blk = self.tables.gather(1, (p // bs)[:, None])[:, 0]   # which block holds that position
        self.k[i][blk, :, p % bs] = k[:, :, 0]                   # write the new key and value there
        self.v[i][blk, :, p % bs] = v[:, :, 0]
        t = int(p.max()) + 1                                          # attend over the longest running request
        nb = self.blocks_for(t)
        kk = self.k[i][self.tables[:, :nb]]                           # gather each request's blocks, in table order:
        vv = self.v[i][self.tables[:, :nb]]                           # [requests, blocks, kv heads, bs, head size]
        r, _, h, _, d = kk.shape
        kk = kk.permute(0, 2, 1, 3, 4).reshape(r, h, nb * bs, d)[:, :, :t]
        vv = vv.permute(0, 2, 1, 3, 4).reshape(r, h, nb * bs, d)[:, :, :t]
        return kk, vv                                                 # [requests, kv heads, t, head size], as SlotCache

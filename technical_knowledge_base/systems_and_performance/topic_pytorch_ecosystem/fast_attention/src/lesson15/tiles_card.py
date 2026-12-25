"""Data of the tile card in Advanced A4: what create_block_mask reports for four rules and three window lengths; writes tiles.json. usage: python -B lesson15/tiles_card.py   (CPU, a few seconds)"""
import json, os
import torch
from torch.nn.attention.flex_attention import create_block_mask
torch.set_num_threads(4); H = os.path.dirname(os.path.abspath(__file__)); LEN = {256: [90, 60, 70, 36], 1024: [300, 200, 400, 124], 4096: [1200, 800, 1600, 496]}; out = {'torch': torch.__version__, 'tile': 128, 'near': 128, 'beginning': 64, 'counts': []}
for T, L in LEN.items():
    text = torch.repeat_interleave(torch.arange(4), torch.tensor(L)); p = torch.arange(T)
    R = {'causal': lambda b, h, q, k: q >= k, 'near': lambda b, h, q, k: (q >= k) & (q - k < 128), 'texts': lambda b, h, q, k: (text[q] == text[k]) & (q >= k), 'beginning': lambda b, h, q, k: (k < 64) | (q >= k)}
    for n, r in R.items():
        b = create_block_mask(r, None, None, T, T, device='cpu'); mixed, full = b.kv_num_blocks.sum().item(), b.full_kv_num_blocks.sum().item(); assert tuple(b.BLOCK_SIZE) == (128, 128)
        out['counts'].append({'T': T, 'rule': n, 'mixed': mixed, 'full': full, 'empty': (T // 128) ** 2 - mixed - full, 'pairs': r(None, None, p[:, None], p).sum().item(), 'lengths': L if n == 'texts' else None})
json.dump(out, open(H + '/tiles.json', 'w'), indent=1); print(json.dumps(out))

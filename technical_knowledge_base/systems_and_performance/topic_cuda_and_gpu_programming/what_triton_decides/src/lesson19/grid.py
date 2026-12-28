"""Does the time follow the number of programs? The same tile, more and more of them (inner size 256, as in the small matmul). usage: grid.py | grid.py small|large (each tile of the list once, for the counters)."""
import sys
import torch
from queue_time import time_us
from search import TILES, launch, random_matmul
if sys.argv[1:]:
    a, b, r = random_matmul(*((4096,) * 3 if sys.argv[1] == 'large' else (512, 256, 1024))); c = torch.zeros_like(r)
    for R, C, K in TILES: launch(a, b, c, R, C, K); torch.cuda.synchronize()
else:
    for R, C, K in ((128, 128, 64), (64, 64, 64)):
        for P, Q in ((1, 1), (4, 8), (8, 16), (12, 16)):
            a, b, c = (torch.rand(*s, device='cuda').half() for s in ((P * R, 256), (256, Q * C), (P * R, Q * C))); launch(a, b, c, R, C, K)
            print(f'tile {R} x {C} | programs {P * Q} | {time_us(lambda: launch(a, b, c, R, C, K), 50):.2f} us', flush=True)

"""Build generation 0's real slice and the held-out real text, from the world's FineWeb rows tokens (read only).
real0: documents of FineWeb rows in a seeded random order (seed 15) until BUDGET tokens are reached (one epoch at BUDGET).
heldout: the next documents until 2,000,000 tokens (never trained on by any generation).
Also writes data/rare.json: token counts on real0 and the rare set (see RARE below)."""
import json, os, numpy as np
from common import *

data = np.memmap(os.path.join(WORLD_TOK, "fineweb.bin"), dtype=np.uint16, mode="r")
starts = np.fromfile(os.path.join(WORLD_TOK, "fineweb.idx"), dtype=np.int64)
order = np.random.default_rng(15).permutation(len(starts) - 1)
real, held, n, i = [], [], 0, 0
while n < BUDGET:
    d = order[i]; i += 1; piece = np.array(data[starts[d]:starts[d + 1]]); real.append(piece); n += len(piece)
m = 0
while m < 2_000_000:
    d = order[i]; i += 1; piece = np.array(data[starts[d]:starts[d + 1]]); held.append(piece); m += len(piece)
assert all(p[-1] == EOT for p in real + held)
print("real0", write_docs("real0", real), "tokens", len(real), "docs")
print("heldout", write_docs("heldout", held), "tokens", len(held), "docs")

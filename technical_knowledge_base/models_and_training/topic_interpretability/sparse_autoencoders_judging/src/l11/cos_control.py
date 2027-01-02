"""cos_control.py (lesson 11): is a decoder cosine of 0.5 between sizes more than chance?
  python cos_control.py   (CPU, about a minute)
For each trained seed (natural mix) and each step of the ladder (size a -> size 2a): the largest cosine between a RANDOM
unit direction in the 384-number space and any decoder row of the larger autoencoder (1,000 directions; we report the
largest over all of them), and, for the real latents of the smaller autoencoder, the share whose best match in the larger
one reaches 0.5. Writes out/cos_control.json."""
import torch
from common import SEEDS, SIZES, ladder_path, load_sae, dump

torch.manual_seed(11)
res = dict(script="cos_control.py", runs={})
for seed in SEEDS:
    dec = {n: torch.nn.functional.normalize(load_sae(ladder_path(n, seed, 7539))[0].W_dec.detach().float(), dim=1) for n in SIZES}
    for a, b in zip(SIZES[:-1], SIZES[1:]):
        r = torch.nn.functional.normalize(torch.randn(1000, dec[b].shape[1]), dim=1)
        rmax = (r @ dec[b].T).max(1).values
        real = (dec[a] @ dec[b].T).max(1).values
        res["runs"][f"s{seed}_{a}_{b}"] = dict(rand_max=round(float(rmax.max()), 3), rand_q99=round(float(rmax.quantile(0.99)), 3),
                                              real_share_05=round(float((real >= 0.5).float().mean()), 3))
        print(seed, a, b, res["runs"][f"s{seed}_{a}_{b}"], flush=True)
dump(res, "cos_control.json")

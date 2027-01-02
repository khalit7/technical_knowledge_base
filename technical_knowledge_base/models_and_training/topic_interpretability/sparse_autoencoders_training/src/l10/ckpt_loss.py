"""ckpt_loss.py (lesson 10): magpie's loss on the lesson's evaluation text (magpie_data.eval_rows: 400 rows of TinyStories
validation, positions 1 to 255 predicted) at every kept checkpoint from step 500, seeds 0 to 2: a scale for the loss an
autoencoder's rewrite adds (section 6: "the rewrite costs as much as stopping training at step ...").
CPU, 8 threads, nice 15. python ckpt_loss.py -> out/ckpt_loss.json"""
import json, os, sys
import torch, torch.nn.functional as F
torch.set_num_threads(8)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import magpie_data as MD  # noqa: E402
sys.path.insert(0, MD.WORLD)
from model import load  # noqa: E402
STEPS = [500, 750, 1000, 1250, 1500, 1750, 2000, 3000, 4000, 5000, 6000, 7000, 7539]


@torch.inference_mode()
def main():
    ev = torch.as_tensor(MD.eval_rows()); out = {}
    for seed in range(3):
        out[seed] = {}
        for st in STEPS:
            m = load(os.path.join(MD.IT, "magpie", "runs", f"magpie_s{seed}", f"ckpt_{st}.pt")).float()
            tot, n = 0.0, 0
            for i in range(0, len(ev), 16):
                r = ev[i:i + 16]; lg = m(r, fast=True)
                tot += float(F.cross_entropy(lg[:, :-1].reshape(-1, lg.shape[-1]), r[:, 1:].reshape(-1), reduction="sum")); n += r[:, 1:].numel()
            out[seed][st] = round(tot / n, 4); print(seed, st, out[seed][st], flush=True)
    json.dump(dict(script="ckpt_loss.py", steps=STEPS, loss=out), open(os.path.join(H, "out", "ckpt_loss.json"), "w"))


if __name__ == "__main__":
    main()

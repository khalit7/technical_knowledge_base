import torch
from fit import build, peak_mb, step

settings = {
    "as it is": {},
    "16 windows": {"batch_size": 16},
    "128 places": {"block_size": 128},
    "8 blocks": {"n_layer": 8},
    "width 512": {"d_model": 512},
}
now = lambda: torch.cuda.memory_allocated() / 1e6

print("in MB        stays    kept    peak")
for name, changes in settings.items():
    model, opt, x, y = build(**changes)
    step(model, opt, x, y)
    stays = now()                # parameters and AdamW's memory
    scores, loss = model(x, y)
    kept = now() - stays         # what forward leaves behind
    del scores, loss
    top = peak_mb(lambda: step(model, opt, x, y))
    print(f"{name:11}{stays:7.1f}{kept:8.1f}{top:8.1f}")
    del model, opt, x, y
